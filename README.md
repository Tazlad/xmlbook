# XML Phonebook for Grandstream Phones

A Docker-based XML phonebook application specifically designed for Grandstream VoIP phones with a modern web interface for managing contacts.

## Features

- **Grandstream-Compatible XML Format**: Generates XML phonebook in the exact format required by Grandstream phones
- **Web-Based Management UI**: Beautiful, responsive interface to add, edit, and delete contacts
- **HTTP Server**: Serves XML phonebook over HTTP for phone integration
- **RESTful API**: Complete CRUD API for contact management
- **Docker Support**: Easy deployment with Docker and Docker Compose
- **Persistent Storage**: Contacts saved to JSON file with volume mounting
- **Multiple Phone Numbers**: Support for both primary phone and mobile numbers
- **Company Information**: Optional company field for business contacts
- **Account Index**: Configure SIP account index (0-15) for each contact

## Quick Start

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd xmlbook
```

2. Start the application:
```bash
docker-compose up -d
```

3. Access the web interface:
```
http://localhost:8080
```

4. Configure your Grandstream phone to use the phonebook:
```
http://[server-ip]:8080/phonebook.xml
```

### Using Docker

```bash
# Build the image
docker build -t xml-phonebook .

# Run the container
docker run -d -p 8080:8080 -v $(pwd)/contacts.json:/app/contacts.json xml-phonebook
```

### Manual Installation (Without Docker)

1. Install Python 3.11+

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Access at `http://localhost:8080`

## Configuring Grandstream Phones

### Setup Steps:

1. **Access Phone Web Interface**: Navigate to your Grandstream phone's web configuration (usually `http://[phone-ip]`)

2. **Navigate to Phonebook Settings**:
   - Go to: `Phonebook` → `XML Phonebook`

3. **Configure XML Server**:
   - **Server Address**: `http://[server-ip]:8080/phonebook.xml`
   - **Refresh Interval**: Set to your preference (e.g., 3600 seconds for hourly updates)

4. **Save and Apply**: Click "Save and Apply" to activate the phonebook

5. **Verify**: Access the phonebook from your Grandstream phone's menu

### Supported Grandstream Models:

- GXP Series (GXP1610, GXP1620, GXP1625, GXP2130, GXP2135, GXP2140, GXP2160, etc.)
- GRP Series (GRP2601, GRP2602, GRP2603, GRP2604, etc.)
- GXV Series (Video phones)
- And other Grandstream models supporting XML phonebook

## API Documentation

### Endpoints

#### Get All Contacts
```http
GET /api/contacts
```

**Response:**
```json
[
  {
    "id": 1,
    "firstName": "John",
    "lastName": "Doe",
    "phone": "+1234567890",
    "mobile": "+0987654321",
    "company": "Acme Corp",
    "accountIndex": 0,
    "createdAt": "2025-01-01T12:00:00"
  }
]
```

#### Add Contact
```http
POST /api/contacts
Content-Type: application/json

{
  "firstName": "John",
  "lastName": "Doe",
  "phone": "+1234567890",
  "mobile": "+0987654321",
  "company": "Acme Corp",
  "accountIndex": 0
}
```

#### Update Contact
```http
PUT /api/contacts/{id}
Content-Type: application/json

{
  "firstName": "Jane",
  "lastName": "Doe",
  "phone": "+1234567890"
}
```

#### Delete Contact
```http
DELETE /api/contacts/{id}
```

#### Get XML Phonebook
```http
GET /phonebook.xml
```

**Response:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<AddressBook>
  <Contact>
    <FirstName>John</FirstName>
    <LastName>Doe</LastName>
    <Phone>
      <phonenumber>+1234567890</phonenumber>
      <accountindex>0</accountindex>
    </Phone>
    <Mobile>
      <phonenumber>+0987654321</phonenumber>
      <accountindex>0</accountindex>
    </Mobile>
    <Company>Acme Corp</Company>
    <Primary>1</Primary>
  </Contact>
</AddressBook>
```

#### Health Check
```http
GET /health
```

## Configuration

### Environment Variables

- `FLASK_ENV`: Set to `production` for production deployment (default: development)

### Data Persistence

Contacts are stored in `contacts.json`. When using Docker Compose, this file is automatically mounted as a volume for persistence.

### Port Configuration

Default port is `8080`. To change:

**Docker Compose:**
Edit `docker-compose.yml`:
```yaml
ports:
  - "9000:8080"  # Change 9000 to your desired port
```

**Docker:**
```bash
docker run -p 9000:8080 xml-phonebook
```

## Architecture

```
xmlbook/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image definition
├── docker-compose.yml    # Docker Compose configuration
├── templates/
│   └── index.html        # Web UI
├── static/               # Static files (CSS, JS)
├── contacts.json         # Contact data storage
└── README.md            # This file
```

## Development

### Running in Development Mode

```bash
# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
export FLASK_ENV=development
python app.py
```

The application will run on `http://localhost:8080` with auto-reload enabled.

### Adding Features

The codebase is organized for easy extension:

- **Backend**: Modify `app.py` to add new API endpoints
- **Frontend**: Edit `templates/index.html` for UI changes
- **XML Format**: Update `generate_grandstream_xml()` function for XML modifications

## Troubleshooting

### Phone Can't Access Phonebook

1. **Check Network Connectivity**: Ensure phone can reach the server
   ```bash
   ping [server-ip]
   ```

2. **Verify Service is Running**:
   ```bash
   docker-compose ps
   curl http://localhost:8080/health
   ```

3. **Check Firewall**: Ensure port 8080 is accessible
   ```bash
   # Linux
   sudo ufw allow 8080

   # Check if port is listening
   netstat -tulpn | grep 8080
   ```

4. **Test XML Endpoint**: Visit `http://[server-ip]:8080/phonebook.xml` in a browser

### Container Won't Start

```bash
# Check logs
docker-compose logs

# Rebuild container
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Data Not Persisting

Ensure the volume mount is correct in `docker-compose.yml`:
```yaml
volumes:
  - ./contacts.json:/app/contacts.json
```

Create an empty `contacts.json` file if it doesn't exist:
```bash
echo "[]" > contacts.json
```

## Security Considerations

This application is designed for internal network use. For production deployments:

1. **Use HTTPS**: Put behind a reverse proxy (nginx, Apache) with SSL
2. **Add Authentication**: Implement user authentication for the web UI
3. **Network Isolation**: Run on internal network, not exposed to internet
4. **Regular Updates**: Keep Docker images and dependencies updated

## License

MIT License - Feel free to use and modify as needed.

## Support

For issues and feature requests, please use the GitHub issue tracker.

## Contributing

Contributions are welcome! Please feel free to submit pull requests.
