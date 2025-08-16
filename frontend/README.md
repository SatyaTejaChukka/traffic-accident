# Frontend - Traffic Accident Severity Prediction

This directory contains the static frontend for the Traffic Accident Severity Prediction application. It is a single-page application built with vanilla HTML, CSS, and JavaScript.

## Features

- A comprehensive form to input accident conditions.
- Client-side validation for required fields.
- Communication with the backend API to get predictions.
- Dynamic display of prediction results, including severity, confidence, and an explanation.
- Loading states and user-friendly error messages.
- A modern, responsive design that works on desktop and mobile devices.

## How to Run

Since this is a purely static website, there is no build process required. You can run it by serving the files with any simple HTTP server.

### Using Python's HTTP Server

If you have Python installed, this is one of the easiest ways to run a local web server.

1.  Navigate to this `frontend` directory in your terminal.

    ```bash
    cd path/to/Traffic-Accident-Severity-Prediction/frontend
    ```

2.  Run the following command (for Python 3):

    ```bash
    python -m http.server 8080
    ```

3.  Open your web browser and go to **[http://localhost:8080](http://localhost:8080)**.

### Using Node.js `serve` package

If you have Node.js installed, you can use the `serve` package.

1.  Install `serve` globally (if you haven't already):

    ```bash
    npm install -g serve
    ```

2.  Navigate to this `frontend` directory and run the server:

    ```bash
    serve -l 8080
    ```

3.  Open your web browser and go to **[http://localhost:8080](http://localhost:8080)**.

### Important Note

For the application to work correctly, the backend API service must be running, as this frontend sends requests to it. By default, it expects the backend to be available at `http://localhost:8000`.
