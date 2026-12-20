# WarmthConnect

### Community-Assisted Winter Donation & Distribution Platform

WarmthConnect is a web-based platform designed to connect winter clothing donors, volunteers, and NGOs to support people in need during cold weather.

The platform helps coordinate winter donations such as blankets, sweaters, and warm clothes. Volunteers can register requests on behalf of people who may not have smartphones or internet access, while NGOs can manage donation matching and distribution.

---

## Problem Statement

During winter, many underprivileged people struggle to access essential warm clothing. At the same time, donated winter items are not always distributed efficiently due to a lack of coordination between donors, volunteers, and NGOs.

WarmthConnect aims to bridge this gap through a centralized digital platform.

## Objectives

- Connect donors with people who need winter essentials.
- Enable volunteers to register beneficiary requests.
- Help NGOs coordinate donations and distributions.
- Maintain organized donation and request records.
- Improve transparency in the donation process.

## Key Features

### Donor Module

- User registration and login.
- Register winter donations.
- Add item type, quantity, and location.
- Upload donation photographs.
- View donation history.

### Volunteer Module

- Register beneficiary requests on behalf of people in need.
- Specify required items, quantity, location, and urgency.
- View registered requests.

### NGO Module

- View donation and beneficiary request information.
- Find matching donations for requests.
- Create donation allocations.
- Track distribution status.
- Mark distributions as completed.

### Cloud Integration

- AWS DynamoDB for application data storage.
- AWS S3 for donation image storage.
- Temporary presigned URLs for viewing uploaded images.

## &#x20;Technology Stack

| Component         | Technology      |
| ----------------- | --------------- |
| Frontend          | Streamlit       |
| Backend           | Python, FastAPI |
| Database          | AWS DynamoDB    |
| Cloud Storage     | AWS S3          |
| API Communication | REST API        |
| Authentication    | JWT             |
| Data Validation   | Pydantic        |
| Image Upload      | Boto3           |
| Server            | Uvicorn         |

## System Architecture

```text
        Users
          |
          v
   Streamlit Frontend
          |
          v
      FastAPI Backend
          |
     +----+-----+
     |          |
     v          v
  DynamoDB    AWS S3
  Database    Image Storage
     |          |
     +----+-----+
          |
          v
  Donation Matching
          |
          v
  NGO Distribution
```

## Application Workflow

1. Donors register and submit winter donation details.
2. Volunteers register beneficiary requests on behalf of people in need.
3. The application stores records in AWS DynamoDB.
4. Donation images are uploaded to AWS S3.
5. NGOs view available donations and beneficiary requests.
6. The system provides rule-based matching based on request and donation details.
7. NGOs create allocations and update distribution status.

## Project Structure

```text
WarmthConnect/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── storage.py
│   ├── donation.py
│   ├── requests.py
│   ├── matching.py
│   ├── distribution.py
│   ├── s3_storage.py
│   └── uploads.py
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

*Additional backend files may be present depending on the project version.*

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/donasripamarthi/WarmthConnect.git
cd WarmthConnect
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Configure the required environment variables and AWS credentials locally.

Set your JWT secret in PowerShell:

```powershell
$env:JWT_SECRET_KEY = "your-secret-value"
```

Configure AWS credentials using the AWS CLI or an appropriate secure AWS credentials provider.

Ensure that the DynamoDB table and S3 bucket are configured in the application settings.

### 5. Run the FastAPI backend

```bash
uvicorn backend.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Run the Streamlit frontend

Open another terminal in the project folder:

```bash
streamlit run app.py
```

The application will open in your browser.

## Security Considerations

- Password hashing is used for user authentication.
- JWT tokens are used for authentication.
- AWS credentials and application secrets should be kept outside the public repository.
- S3 donation images are stored privately and accessed through temporary presigned URLs.

## Future Enhancements

- SMS notifications for donation and distribution updates.
- Location-based donation discovery.
- Enhanced analytics dashboard for NGOs.
- Improved beneficiary tracking.
- Mobile-friendly application experience.
- Integration with additional community organizations.

## Project Information

**Project Name:** WarmthConnect

**Domain:** Community Service / Social Impact Technology

**Developed Using:** Python, FastAPI, Streamlit and AWS

**GitHub Repository:**
[https://github.com/donasripamarthi/WarmthConnect](https://github.com/donasripamarthi/WarmthConnect)

## Our Mission

To make winter donations more accessible, organized, and impactful by connecting people who want to help with communities that need support.

**Together, we can spread warmth and make a difference!**&#x20;
