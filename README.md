# Project0 Website

A web application built with Flask.

## Setup

1. Create and activate virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python src/app.py
   ```

4. Open browser to: http://localhost:5000

## Project Structure

```
project0/
├── src/                    # Application source code
│   ├── static/            # Static files (CSS, JS, images)
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   ├── templates/         # HTML templates
│   └── app.py            # Main application file
├── tests/                 # Test files
├── docs/                  # Documentation
├── venv/                  # Virtual environment (ignored)
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Development

- Activate virtual environment: `source venv/bin/activate`
- Install new packages: `pip install <package> && pip freeze > requirements.txt`
- Run tests: `pytest`