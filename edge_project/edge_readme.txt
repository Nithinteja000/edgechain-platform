# 1. Activate venv
venv\Scripts\activate

# 2. requirements
pip install -r requirements.txt

# 3. Database Creation
create database edge_db;

# 4. Migrate
python manage.py makemigrations
python manage.py migrate

# 5. Generate all data
python generate_dataset.py

# 6. Run server
python manage.py runserver





Admin  →  admin  /  admin123
User   →  user1  /  user1234