import random
import re
import time
from dataclasses import dataclass


_PORT_STATE = {}


def parse_candidates(text: str):
    if not text:
        return []
    text = text.replace(",", ".")
    values = []
    for token in re.findall(r"-?\d+(?:\.\d+)?", text):
        try:
            values.append(float(token))
        except ValueError:
            pass
    return values


def latest_complete_frame(buffer: str, fallback_len: int = 200):
    if not buffer:
        return ""

    last_n = buffer.rfind("\n")
    last_r = buffer.rfind("\r")
    cut = max(last_n, last_r)

    if cut == -1:
        return buffer[-fallback_len:]

    upto = buffer[:cut]
    last_n2 = upto.rfind("\n")
    last_r2 = upto.rfind("\r")
    start = max(last_n2, last_r2)

    frame = upto[start + 1:] if start != -1 else upto
    frame = frame.strip()
    return frame if frame else buffer[-fallback_len:]


def stabilize_candidates(candidates, last_value):
    if not candidates:
        return candidates

    if last_value is not None and last_value >= 10:
        large = [value for value in candidates if value >= 10]
        if large:
            return large

    try:
        maximum = max(candidates)
        minimum = min(candidates)
        if (
            maximum >= 10
            and minimum >= 0
            and minimum <= 2
            and (maximum / max(minimum, 0.001)) >= 20
        ):
            large = [value for value in candidates if value >= 10]
            if large:
                return large
    except (TypeError, ValueError):
        pass

    return candidates


def pick_moving_value(candidates, last_value):
    if not candidates:
        return None

    realistic = [value for value in candidates if -5 <= value <= 5000]
    if realistic:
        candidates = realistic

    non_negative = [value for value in candidates if value >= 0]
    if non_negative:
        candidates = non_negative

    if last_value is None:
        return candidates[-1]

    closest = min(candidates, key=lambda value: abs(value - last_value))

    if abs(closest - last_value) > 10:
        return candidates[-1]

    return closest


@dataclass
class WeightResult:
    ok: bool
    status: str
    weight: float | None
    port: str
    raw: str = ""
    error: str = ""


class DemoWeightReader:
    def read(self, port="DEMO", baud=9600):
        state = _PORT_STATE.setdefault("DEMO", {"last": 78.40})

        # Small movement makes the demo look like a real scale stabilizing.
        delta = random.uniform(-0.25, 0.25)
        next_value = max(1.0, min(180.0, state["last"] + delta))
        state["last"] = round(next_value, 2)

        return WeightResult(
            ok=True,
            status="connected",
            weight=state["last"],
            port="DEMO",
            raw=f"ST,{state['last']:.2f} kg",
        )


class SerialWeightReader:
    def read(self, port="COM3", baud=9600):
        try:
            import serial
            from serial.tools import list_ports
        except ImportError:
            return WeightResult(
                ok=False,
                status="not_connected",
                weight=None,
                port=port,
                error="pyserial is not installed.",
            )

        state = _PORT_STATE.setdefault(port, {"buf": "", "last": None, "last_ts": 0.0})
        connection = None

        try:
            ports_to_try = [port]
            for detected in [item.device for item in list_ports.comports()]:
                if detected not in ports_to_try:
                    ports_to_try.append(detected)

            last_error = None

            for candidate_port in ports_to_try:
                try:
                    connection = serial.Serial(
                        port=candidate_port,
                        baudrate=baud,
                        timeout=0.08,
                        bytesize=serial.EIGHTBITS,
                        parity=serial.PARITY_NONE,
                        stopbits=serial.STOPBITS_ONE,
                    )
                    port = candidate_port
                    break
                except Exception as exc:
                    last_error = exc

            if connection is None:
                raise RuntimeError(f"No available COM port found. Last error: {last_error}")

            deadline = time.time() + 0.18
            chunk_bytes = b""

            while time.time() < deadline:
                waiting = connection.in_waiting
                data = connection.read(waiting if waiting > 0 else 64)
                if data:
                    chunk_bytes += data
                time.sleep(0.01)

            chunk = chunk_bytes.decode("utf-8", errors="ignore")
            if chunk:
                state["buf"] += chunk
                state["buf"] = state["buf"][-500:]

            tail = latest_complete_frame(state["buf"])
            candidates = parse_candidates(tail)
            candidates = stabilize_candidates(candidates, state["last"])
            weight = pick_moving_value(candidates, state["last"])

            if weight is None:
                return WeightResult(
                    ok=True,
                    status="no_readings",
                    weight=None,
                    port=port,
                    raw=tail.strip(),
                )

            state["last"] = weight
            state["last_ts"] = time.time()

            return WeightResult(
                ok=True,
                status="connected",
                weight=float(weight),
                port=port,
                raw=tail.strip(),
            )

        except Exception as exc:
            return WeightResult(
                ok=False,
                status="not_connected",
                weight=None,
                port=port,
                error=str(exc),
            )
        finally:
            try:
                if connection is not None:
                    connection.close()
            except Exception:
                pass
