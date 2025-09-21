# Google Sheets to SQL Connector for Metabase

## 🚀 Overview

This project provides a web-based solution to bridge the gap between Google Sheets and BI-tools like Metabase (specifically its open-source version), which lack native support for Google Sheets as a direct data source.

The core idea is to create an intermediary service that:
1.  **Connects** to your Google Account using a service account key.
2.  **Reads** data from specified Google Sheets.
3.  **Loads** this data into a persistent SQLite database file.
4.  **Provides** a standard database connection that Metabase can use to query and visualize your spreadsheet data.

This allows you to leverage the powerful data visualization capabilities of Metabase with the flexibility and collaborative nature of Google Sheets.

## ✨ Features

- **Web-Based UI**: Simple and intuitive interface to manage your Google Sheets connections.
- **Secure Authentication**: The application is protected by a password set on the first run.
- **Automatic Syncing**: Schedule automatic updates to keep your database in sync with your Google Sheets.
- **Selective Import**: Choose which worksheets to import and define data types for each column.
- **Dockerized**: The entire application (backend, frontend, and proxy) is containerized for easy deployment and scalability.

---

## 🛠️ Tech Stack

### Backend

- **Python 3.11**: The core programming language.
- **FastAPI**: A modern, high-performance web framework for building APIs.
- **SQLAlchemy**: The SQL toolkit and Object-Relational Mapper (ORM) for database interactions.
- **Gspread**: A Python library to interact with the Google Sheets API.
- **Pandas**: Used for efficient data manipulation and loading into the database.
- **APScheduler**: For scheduling background synchronization tasks.

### Frontend

- **React**: A JavaScript library for building user interfaces.
- **React Router**: For client-side navigation between pages.
- **React Icons**: For a clean, icon-based user interface.
- **CSS**: Custom styling for a modern, dark-themed UI.

### Deployment

- **Docker & Docker Compose**: For containerizing and orchestrating the application services.
- **Nginx**: A high-performance web server used as a reverse proxy to serve the frontend and route API requests.

---

## 🔧 How It Works

The application consists of two main services orchestrated by Docker Compose:

1.  **Backend (FastAPI)**:
    - Manages all business logic.
    - Handles authentication and secure endpoints.
    - Communicates with the Google Sheets API to fetch data.
    - Manages two SQLite databases stored in the `data/` directory:
        - `metadata.db`: Stores configuration, such as which sheets are installed, their update schedules, and system settings (like the admin password).
        - `data.db`: Stores the actual data imported from the Google Sheets, with each worksheet becoming a separate table.
    - Runs a scheduler for automatic data synchronization.

2.  **Frontend (React)**:
    - Provides the user interface for managing the application.
    - Communicates with the backend via a REST API.
    - All API requests from the frontend are routed through the Nginx proxy.

3.  **Nginx Proxy**:
    - Acts as the single entry point for the application.
    - Serves the static, built React application files.
    - Forwards all requests starting with `/api/` to the backend service, ensuring seamless communication between the frontend and backend.

---

## ⚙️ Getting Started

### Prerequisites

- [Docker](https://www.docker.com/get-started)
- [Docker Compose](https://docs.docker.com/compose/install/)

### Installation & Launch

1.  **Clone the Repository**:
    ```bash
    git clone <your-repository-url>
    cd <your-repository-name>
    ```

2.  **Create a Google Service Account**:
    - Follow the [official Google Cloud documentation](https://cloud.google.com/iam/docs/creating-managing-service-account-keys) to create a service account.
    - Download the JSON key file.
    - **Important**: Share your Google Sheets with the `client_email` found inside the JSON key file (grant at least "Viewer" access).

3.  **Prepare the Environment**:
    - Create a `.env` file in the project root directory. This file will store your secret key.
    - Add the following line to the `.env` file, replacing `<your-super-secret-key>` with a long, random string:
      ```
      SECRET_KEY=<your-super-secret-key>
      ```

4.  **Build and Run with Docker Compose**:
    - From the project root, run the following command:
      ```bash
      docker-compose up --build
      ```
    - The `--build` flag forces Docker to rebuild the images, which is recommended for the first run.

5.  **Initial Setup**:
    - Open your web browser and navigate to `http://localhost:3000`.
    - On your first visit, you will be prompted to create a password for the application.
    - After setting the password, upload your Google Service Account JSON key file using the icon in the header.
    - You are now ready to start importing your Google Sheets!