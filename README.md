# Django project 

To run the project after cloning/setting up environment: 

pip install -r requirements.txt

Put in Google Gemini API key: 

export GOOGLE_API_KEY="..." (Mac/Linux) 

or 

set GOOGLE_API_KEY="..." (Windows)

python manage.py migrate

python manage.py runserver -> gives link to webform for project

To test: 

python manage.py test main_app.tests --verbosity=2

Note: This prototype project was created independently as part of a technical interview and contains no proprietary or confidential information/code. 