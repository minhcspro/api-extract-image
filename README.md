# Api Extract Image

## Overview
FastAPI/Flask service for extracting, downloading, and processing images from web pages.

## Key Features
- **Proxy Support**: Routes requests through configurable HTTP/4G proxies.

## API Endpoints
| Method | Endpoint |
| --- | --- |
| `POST` | `/extract-info/` |

## Project Structure
```text
api-extract-image/
├── .gitignore
├── README.md
├── extract_image/
```

## Setup & Usage
1. Configure your environment variables and run the main script.


## Output Sample
```json
{
  "error": "<error>",
  "detail": "<detail>"
}
```

## Security Note
All sensitive credentials, internal IPs, SSL certificates, and browser session profiles have been removed from this repository. Use `.env.example` and `settings.py` placeholders to configure your local environment.
