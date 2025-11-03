# PySmartAcademy - Django Education Platform

A comprehensive online learning platform built with Django and TailwindCSS for teaching Django, Python, and web development.

## Features

- Video course hosting with YouTube embeds
- Free and paid courses with Paystack payment integration
- User authentication and dashboard
- Course and lesson management
- Customizable ad system
- Responsive design with TailwindCSS

## Installation

1. Clone the repository
2. Create a virtual environment:
   \`\`\`bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   \`\`\`

3. Install dependencies:
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

4. Create a `.env` file based on `.env.example` and add your configuration

5. Run migrations:
   \`\`\`bash
   python manage.py makemigrations
   python manage.py migrate
   \`\`\`

6. Create a superuser:
   \`\`\`bash
   python manage.py createsuperuser
   \`\`\`

7. Run the development server:
   \`\`\`bash
   python manage.py runserver
   \`\`\`

8. Visit http://127.0.0.1:8000 in your browser

## Project Structure

- `core/` - Homepage and general pages
- `accounts/` - User authentication and dashboard
- `courses/` - Course and lesson management
- `payments/` - Paystack payment integration
- `ads/` - Advertisement management system

## Configuration

### Paystack Setup

1. Sign up at https://paystack.com
2. Get your API keys from the dashboard
3. Add them to your `.env` file

## Admin Panel

Access the admin panel at http://127.0.0.1:8000/admin to:
- Manage courses and lessons
- View user purchases
- Configure advertisements
- Manage users

## License

MIT License
