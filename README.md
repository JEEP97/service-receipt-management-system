
# Service Receipt Management System (SRMS)

A Django-based Service Receipt Management System designed to manage customers, services, receipts, and payments efficiently.

The system provides a structured way to issue service receipts, track payments, monitor outstanding balances, and maintain accurate transaction records.

## Project Overview

The Service Receipt Management System (SRMS) is a web-based application built with Django and PostgreSQL.

It is designed to simplify service-based business transactions by providing tools for customer management, service pricing, receipt generation, payment tracking, and receipt management.

The application supports multiple currencies (GHS and USD) and includes validation rules to protect transaction integrity.


## Key Features

### 1. User Management
- Custom Django user model built on `AbstractUser`.
- Supports administrative and staff-level access.

### 2. Customer Management
- Create, view, update, and manage customer records.
- Maintain customer information for service transactions.

### 3. Service Management
- Manage available services and their prices.
- Support for Ghanaian Cedi (GHS) and US Dollar (USD).
- Preserve historical service descriptions and prices on receipt items.

### 4. Receipt Management
- Generate unique receipt numbers automatically.
- Add multiple service items to a receipt.
- Automatically calculate receipt totals.
- Track receipt status (issued or voided).
- Record the staff member who issued or voided a receipt.
- Require a reason when voiding a receipt.

### 5. Payment Management
- Record payments against receipts.
- Automatically calculate amounts paid and outstanding balances.
- Track payment status (unpaid, partially paid, or fully paid).
- Prevent overpayments.
- Prevent payments against voided receipts.

### 6. Transaction Integrity
- Validate receipt and payment data.
- Prevent changes to receipt items after payments have been recorded.
- Prevent changes to customer or currency after payments have been recorded.
- Prevent unauthorized modifications to voided receipts.
- Protect historical transaction records.


## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django 6.1.3 | Backend web framework |
| PostgreSQL | Relational database management system |
| Psycopg | PostgreSQL database adapter |
| python-dotenv | Secure environment variable management |
| Git | Version control |
| GitHub | Source code hosting and collaboration |

## Project Structure

```text
service_receipt_system/
│
├── accounts/       # Custom user model and account management
├── customers/      # Customer management
├── services/       # Service catalogue and pricing
├── receipts/       # Receipt, receipt item and payment management
├── config/         # Django project configuration and settings
├── manage.py       # Django command-line utility
├── .gitignore      # Excludes sensitive and unnecessary files
└── README.md       # Project documentation
```


## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/JEEP97/service-receipt-management-system.git
```

Navigate into the project directory:

```bash
cd service-receipt-management-system
```

### 2. Create a Virtual Environment

```bash
python -m venv env
```

Activate the virtual environment.

**Windows (Git Bash):**

```bash
source env/Scripts/activate
```

**Linux/macOS:**

```bash
source env/bin/activate
```

### 3. Install Dependencies

```bash
pip install Django==6.1.3 psycopg[binary] python-dotenv
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
DJANGO_SECRET_KEY=your-secret-key
DB_NAME=service_receipt_db
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432
```

Replace the placeholder values with your own credentials.

**Important:** Never commit your `.env` file or expose your secret key and database password publicly.

### 5. Create the PostgreSQL Database

Create a PostgreSQL database named:

```text
service_receipt_db
```

Ensure the database credentials match those configured in your `.env` file.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the prompts to create your administrator account.

### 8. Run the Development Server

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

Access the Django administration interface at:

```text
http://127.0.0.1:8000/admin/
```


## Security Considerations

- Sensitive credentials and Django secret keys are stored in environment variables.
- The `.env` file is excluded from version control using `.gitignore`.
- Database backups and SQLite database files are excluded from the public repository.
- Django's built-in authentication system is used for user management.
- Business rules and model-level validations help protect financial transaction integrity.

**Note:** Before deploying to production, configure secure HTTPS, appropriate Django production settings, restricted database access, and proper backup procedures.

## Future Improvements

Planned enhancements include:

- [ ] Docker containerization.
- [ ] REST API development using Django REST Framework.
- [ ] Mobile application integration.
- [ ] Cloud deployment using AWS.
- [ ] Automated testing for business logic and payment workflows.
- [ ] Improved reporting and financial analytics.
- [ ] Role-based permissions for different staff responsibilities.

## Author

**Japheth Pazzival Ettey**

GitHub: [@JEEP97](https://github.com/JEEP97)

## License

This project is currently available for educational and portfolio purposes. A formal open-source license has not yet been selected.
