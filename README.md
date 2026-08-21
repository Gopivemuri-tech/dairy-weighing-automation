# Milk Dairy Weighing Automation & Offline Sync System

A clean portfolio implementation of a real-world dairy weighment workflow using **Python, Django, JavaScript/AJAX, PySerial and SQLite**.

The project automatically captures weight from a serial weighing scale, prevents manual weight editing, validates can capacity, stores data locally, and can synchronize local records to a second database when connectivity is available.

> This repository is a sanitized portfolio/demo implementation. It contains no company credentials, production database details, customer data, or proprietary branding.

## Why this project

In a dairy collection workflow, manually entering scale readings can lead to typing mistakes, incorrect weights and unnecessary re-entry. This application reduces manual intervention by reading the weighing scale through a serial port and automatically placing the live weight into the collection form.

## Main Features

- Live weight capture from a weighing scale using **PySerial**
- Automatic COM-port fallback when the preferred port is unavailable
- Numeric parsing and basic stabilization of noisy serial readings
- **Demo Mode** so recruiters can test the project without physical hardware
- Automatic current date and AM/PM shift
- Center, milk type, sample code, can capacity and can-count entry
- Can-capacity validation: `weight <= capacity × cans`
- Weight field is read-only to prevent manual manipulation
- Last-used sample and total-can summary
- Duplicate entry protection
- Local database storage for offline operation
- Local-to-server database synchronization
- `update_or_create` based sync to reduce duplicate server records
- Local rows are deleted only after successful server synchronization
- Local and server record views
- Simple responsive portfolio UI

## Tech Stack

- Python
- Django
- JavaScript / Fetch API
- HTML / CSS
- PySerial
- SQLite for the public demo
- Serial communication / hardware integration

## Architecture

```mermaid
flowchart LR
    A[Weighing Scale] -->|Serial / COM Port| B[PySerial Reader]
    B --> C[Django Weight API]
    C --> D[Browser UI]
    D --> E[Validation]
    E --> F[(Local Database)]
    F -->|Sync when available| G[(Server Database)]
```

## Quick Start - Windows

### Option A: one-click demo setup

Run:

```bat
SETUP_DEMO.bat
```

The script creates a virtual environment, installs requirements, applies migrations to both demo databases, loads sample centers and starts Django.

Then open:

`http://127.0.0.1:8000/`

### Option B: manual setup

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py migrate --database=server
python manage.py seed_demo
python manage.py runserver
```

## Demo Mode

The public repository defaults to demo mode, so no weighing scale is required.

The UI generates realistic simulated weight values while the scale is "connected".

To use a physical serial scale:

1. Copy `.env.example` to `.env`
2. Set:

```env
WEIGHING_MODE=real
WEIGHING_PORT=COM3
WEIGHING_BAUD=9600
```

3. Connect the weighing scale.
4. Start the Django server.
5. Click **Connect Scale**.

If the preferred COM port is unavailable, the reader also checks other detected serial ports.

## Main Workflow

1. Choose date, shift, source and milk type.
2. Click **Connect Scale**.
3. Live weight is polled from Django every 250 ms.
4. Select a center and enter sample code, can capacity and number of cans.
5. The live scale value automatically fills the read-only weight field.
6. Add the row to the batch.
7. Save the batch.
8. Records are stored in the local database.
9. Open **Sync** and push records to the demo server database.
10. Successfully synchronized local records are removed from the local queue.

## Validation

For every row:

```text
Maximum allowed weight = Can capacity × Number of cans
```

Example:

```text
Can capacity = 40 kg
Number of cans = 3
Maximum allowed = 120 kg
```

A reading greater than 120 kg is rejected.


## Screenshots

### Live Weighment Automation

The scale connection screen shows the current hardware/demo connection state and automatically updates the live weight field.

![Live Weighment Automation](docs/screenshots/01-live-weighment.png)

### Batch Entry

Multiple weighment rows can be reviewed before they are committed to the local database.

![Batch Entry](docs/screenshots/02-batch-entry.png)

### Offline-to-Server Synchronization

Locally stored records are pushed to the server database when connectivity is available. Successfully synchronized local rows are then removed from the pending queue.

![Database Synchronization](docs/screenshots/03-database-sync.png)

## Project Structure

```text
dairy-weighing-automation/
├── config/
├── weighing/
│   ├── management/commands/
│   ├── migrations/
│   ├── services/
│   │   ├── serial_reader.py
│   │   └── sync_service.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── templates/weighing/
├── static/weighing/
├── .env.example
├── .gitignore
├── requirements.txt
├── SETUP_DEMO.bat
└── manage.py
```

## Portfolio Notes

This repository intentionally uses generic demo centers and local SQLite databases. Production credentials, internal domains, company data, original Git history and unrelated business modules are not included.

## Future Improvements

- Authentication and user roles
- Retry queue and sync audit log
- Configurable serial data formats per scale model
- WebSocket live-weight stream
- Export to Excel/PDF
- Docker deployment
- Automated integration tests with a virtual serial device

## Author

**Gopi Vemuri**  
B.Tech Final Year Student | Python & Django Developer
