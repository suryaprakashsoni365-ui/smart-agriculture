# MySQL Setup Guide
## Smart Agriculture Monitoring System

### Option 1: Install MySQL Locally

#### Windows
1. Download MySQL Installer from https://dev.mysql.com/downloads/installer/
2. Run installer
3. Choose "Developer Default" or "Full"
4. Set root password
5. Complete installation

#### macOS
```bash
# Using Homebrew
brew install mysql
brew services start mysql
mysql_secure_installation
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install mysql-server
sudo systemctl start mysql
sudo mysql_secure_installation
```

### Option 2: Use Docker

```bash
# Pull MySQL image
docker pull mysql:8

# Run MySQL container
docker run -d \
  --name smart-agri-mysql \
  -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD=root \
  -e MYSQL_DATABASE=smart_agriculture \
  mysql:8
```

### Option 3: Use Cloud MySQL

1. Create free account on https://www.dbvisualizer.com/s/downloads/
2. Or use Railway, Render, or PlanetScale free tiers

---

## Create Database

### Using MySQL CLI
```bash
mysql -u root -p
```

### Create Database and User
```sql
-- Create database
CREATE DATABASE smart_agriculture CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create user (optional)
CREATE USER 'smartagri'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON smart_agriculture.* TO 'smartagri'@'localhost';
FLUSH PRIVILEGES;
```

---

## Run Schema (Optional)

The Flask app creates tables automatically. But you can also run schema.sql:

```bash
mysql -u root -p smart_agriculture < database/schema.sql
```

---

## Configure Environment

Edit `.env` file:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=smart_agriculture
```

---

## Verify Connection

```bash
# Test MySQL connection
mysql -u root -p -e "SHOW DATABASES;"
```

You should see `smart_agriculture` in the list.

---

## Troubleshooting

| Error | Solution |
|-------|----------|
| Access denied | Check username/password |
| Can't connect to MySQL | Check MySQL is running |
| Port 3306 in use | Change port or stop other MySQL |
| Unknown database | Run CREATE DATABASE command |

