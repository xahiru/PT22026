# How to run

## Frontend only (fake data, no backend)
    cd frontend
    python -m http.server 5500
Open http://localhost:5500

## With the test backend (fake mask and numbers, not for submission)
Terminal 1:
    cd test-backend
    python -m pip install fastapi uvicorn python-multipart pillow
    python app.py
Then set `USE_MOCK = false` in frontend/config.js.
Terminal 2: run the frontend as above, and press Ctrl+F5 in the browser.
