# PySmartAcademy Setup Instructions

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Virtual environment (recommended)
- Paystack account (for payment processing)

## Installation Steps

### 1. Extract and Navigate to Project

Extract the downloaded ZIP file and navigate to the project directory:

\`\`\`bash
cd pysmartacademy
\`\`\`

### 2. Create Virtual Environment

\`\`\`bash
python -m venv venv
\`\`\`

Activate the virtual environment:

**On Windows:**
\`\`\`bash
venv\Scripts\activate
\`\`\`

**On macOS/Linux:**
\`\`\`bash
source venv/bin/activate
\`\`\`

### 3. Install Dependencies

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 4. Configure Environment Variables

Create a `.env` file in the project root directory:

\`\`\`bash
cp .env.example .env
\`\`\`

Edit the `.env` file and add your configuration:

\`\`\`
SECRET_KEY=your-secret-key-here-generate-a-random-string
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Paystack Configuration (Get from https://dashboard.paystack.com/#/settings/developer)
PAYSTACK_SECRET_KEY=sk_test_your_secret_key
PAYSTACK_PUBLIC_KEY=pk_test_your_public_key
\`\`\`

**To generate a SECRET_KEY:**
\`\`\`bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
\`\`\`

### 5. Run Database Migrations

\`\`\`bash
python manage.py makemigrations
python manage.py migrate
\`\`\`

### 6. Create Superuser (Admin Account)

\`\`\`bash
python manage.py createsuperuser
\`\`\`

Follow the prompts to create your admin account.

### 7. Create Static Files Directory

\`\`\`bash
mkdir -p static media
\`\`\`

### 8. Run Development Server

\`\`\`bash
python manage.py runserver
\`\`\`

The application will be available at: **http://127.0.0.1:8000**

### 9. Access Admin Panel

Navigate to: **http://127.0.0.1:8000/admin**

Log in with the superuser credentials you created.

## Paystack Setup (IMPORTANT)

### Getting Your Paystack API Keys

1. **Sign up** at https://paystack.com
2. **Verify your email** and complete account setup
3. **Navigate to Settings** → Developer/API
4. **Copy your test keys**:
   - Secret Key (starts with `sk_test_...`)
   - Public Key (starts with `pk_test_...`)
5. **Add to `.env` file**:
   \`\`\`
   PAYSTACK_SECRET_KEY=sk_test_your_actual_key_here
   PAYSTACK_PUBLIC_KEY=pk_test_your_actual_key_here
   \`\`\`

### Testing Payments

Use Paystack test cards for testing:
- **Card Number**: 4084084084084081
- **CVV**: Any 3 digits
- **Expiry**: Any future date
- **PIN**: 0000
- **OTP**: 123456

### Going Live

When ready for production:
1. Complete Paystack business verification
2. Get your live API keys from Paystack dashboard
3. Update `.env` with live keys (starting with `sk_live_...` and `pk_live_...`)
4. Set `DEBUG=False` in `.env`

## Adding Content

### Add Courses

1. Go to Admin Panel → Courses → Add Course
2. Fill in course details (title, description, price, etc.)
3. Mark as "Published" to make it visible
4. Add lessons to the course

### Add Lessons

1. Go to Admin Panel → Lessons → Add Lesson
2. Select the course
3. Add YouTube video URL (full URL or video ID)
4. Set order and mark as free preview if needed

### Add Advertisements

1. Go to Admin Panel → Advertisements → Add Advertisement
2. Upload image or add text content
3. Set position (Top Banner, Sidebar, etc.)
4. Set priority and activation status

## Troubleshooting

### Payment Initialization Failed

**Error**: "Failed to initialize payment. Please try again."

**Solutions**:
1. **Check Paystack Keys**: Ensure `PAYSTACK_SECRET_KEY` is set in `.env`
2. **Verify Key Format**: Test keys start with `sk_test_`, live keys with `sk_live_`
3. **Check Internet Connection**: Payment system requires internet access
4. **View Debug Info**: Check terminal output for detailed error messages
5. **Verify Paystack Account**: Ensure your Paystack account is active

**Common Causes**:
- Missing or incorrect API keys in `.env` file
- Using live keys without business verification
- Network connectivity issues
- Invalid email format for user account

### Port Already in Use

If port 8000 is already in use, run on a different port:
\`\`\`bash
python manage.py runserver 8080
\`\`\`

### Static Files Not Loading

Run:
\`\`\`bash
python manage.py collectstatic
\`\`\`

### Database Errors

Delete `db.sqlite3` and run migrations again:
\`\`\`bash
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
\`\`\`

### Module Not Found Errors

Ensure virtual environment is activated and dependencies are installed:
\`\`\`bash
pip install -r requirements.txt
\`\`\`

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Add your domain to `ALLOWED_HOSTS`
3. Use a production database (PostgreSQL recommended)
4. Configure static file serving with WhiteNoise or a CDN
5. Use environment variables for sensitive data
6. Enable HTTPS
7. Use Paystack live keys (after business verification)
8. Set up proper error logging

## Project Structure

\`\`\`
pysmartacademy/
├── accounts/          # User authentication and profiles
├── ads/              # Advertisement management
├── core/             # Homepage and general pages
├── courses/          # Course and lesson management
├── payments/         # Paystack payment integration
├── templates/        # HTML templates
├── static/           # Static files (CSS, JS, images)
├── media/            # User uploaded files
└── pysmartacademy/   # Project settings
\`\`\`

## Support

For issues or questions, refer to:
- Django Documentation: https://docs.djangoproject.com
- Paystack Documentation: https://paystack.com/docs
- TailwindCSS Documentation: https://tailwindcss.com/docs
