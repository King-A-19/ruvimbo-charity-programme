# Ruvimbo Charity Programme

A modernized charity donation platform built with **Flask** and integrated with **Paystack** to support secure online donations in South African Rand (ZAR).

The Ruvimbo Charity Programme aims to support underprivileged youth in Southern Africa by collecting donations that help provide essential items such as school stationery, sanitary products, clothing and food.

## Features

- **Responsive interface** – modern, mobile-friendly pages.
- **User authentication** – account registration, login and logout.
- **Donation processing** – accept donations in ZAR through Paystack Checkout.
- **Payment verification** – verify transactions against Paystack before marking donations as successful.
- **Webhook integration** – securely process Paystack payment notifications using signature verification.
- **Donation records** – store donor details, payment references, amounts and transaction statuses.
- **Database support** – SQLite for local development, with PostgreSQL connection support.
- **Security measures** – password hashing, CSRF protection and secure session-cookie configuration.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | SQLite, SQLAlchemy, PostgreSQL support |
| Authentication | Flask-Login, Werkzeug |
| Payments | Paystack API |
| Forms and security | Flask-WTF, CSRF protection |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Version control | Git, GitHub |

## Project Structure

```text
CHARITY-PROGRAM/
├── instance/
│   └── database.db
├── system/
│   ├── static/
│   │   ├── css/
│   │   ├── font-aws/
│   │   ├── img/
│   │   └── js/
│   ├── templates/
│   │   ├── about.html
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── login.html
│   │   ├── payment.html
│   │   ├── sign_up.html
│   │   ├── success_payment.html
│   │   └── wedo.html
│   ├── __init__.py
│   ├── auth.py
│   ├── models.py
│   ├── payments.py
│   └── views.py
├── .env.example
├── .gitignore
├── app.py
├── migrate_payments.py
├── requirements.txt
├── verify_payments.py
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or later recommended.
- Git.
- A Paystack account for payment integration testing.

### 1. Clone the repository

```bash
git clone https://github.com/King-A-19/ruvimbo-charity-programme.git
cd ruvimbo-charity-programme
```

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file from the example:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Add your configuration to `.env`:

```dotenv
FLASK_SECRET_KEY=your-generated-secret-key
PAYSTACK_PUBLIC_KEY=your-paystack-public-key
PAYSTACK_SECRET_KEY=your-paystack-secret-key
FLASK_ENV=development
DATABASE_URL=
```

- `FLASK_SECRET_KEY`: A securely generated secret used by Flask.
- `PAYSTACK_PUBLIC_KEY`: Your Paystack public key.
- `PAYSTACK_SECRET_KEY`: Your Paystack secret key.
- `FLASK_ENV`: Set to `development` for local development.
- `DATABASE_URL`: Optional database connection string. Leave empty to use the default SQLite database.

**Important:** Never commit your `.env` file or expose your Paystack secret key. The `.env.example` file contains placeholders only.

### 5. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Paystack Integration

The application uses Paystack to process donations in South African Rand (ZAR).

The payment workflow:

1. A donor completes the donation form.
2. The application validates the submitted information and saves a pending donation record.
3. A transaction is initialized through the Paystack API.
4. The donor is redirected to Paystack Checkout.
5. Paystack redirects the donor back to the application.
6. The application verifies the transaction reference, amount, currency and payment status.
7. A signed Paystack webhook provides an additional payment confirmation mechanism.
8. Successful donations are recorded in the database.

### Webhook Configuration

Configure the following endpoint in your Paystack dashboard:

```text
https://your-domain.com/payment/webhook
```

The webhook endpoint verifies the `X-Paystack-Signature` header before processing payment notifications.

**Payment testing:** The current integration has been tested using Paystack test-mode credentials. No live payments should be processed until production credentials, webhook configuration and deployment settings have been configured and verified.

## Application Routes

| Route | Description |
|---|---|
| `/` | Home page |
| `/about` | About the charity |
| `/wedo` | What we do |
| `/login` | User login |
| `/sign-up` | Account registration |
| `/logout` | User logout |
| `/payment` | Donation page |
| `/charge` | Initialize a donation |
| `/payment/callback` | Paystack payment callback |
| `/payment/webhook` | Paystack webhook |
| `/success_payment` | Donation confirmation |

## Database

The SQLite database is created locally when the application initializes. Local database files are excluded from version control.

## Security Considerations

- Passwords are hashed before being stored.
- CSRF protection is enabled.
- Secret keys are loaded through environment variables.
- Payment status is verified with Paystack rather than relying solely on the browser redirect.
- Webhook signatures are checked using HMAC SHA-512.
- Sensitive environment files and local database files are excluded from version control.

## Future Improvements

- Production deployment and PostgreSQL configuration.
- Donation management dashboard.
- Automated donor email notifications.
- Improved donation reporting and analytics.
- Additional automated tests.

---

*Built as a charity platform modernization project, with a focus on backend development, payment integration, database management and secure web application practices.*