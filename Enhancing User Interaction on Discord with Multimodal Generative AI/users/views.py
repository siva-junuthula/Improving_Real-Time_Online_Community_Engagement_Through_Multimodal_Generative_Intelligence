
from django.shortcuts import render

from users.forms import  UserRegistrationForm
from django.shortcuts import render, redirect
from django.contrib import messages

from .models import UserRegistrationModel
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import UserRegistrationModel


def base(request):
    return render(request,'base.html')



def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'You have been successfully registered') 
            return render(request,'UserRegistration.html')
        else:
            messages.error(request, 'Email or Mobile Already Exists')
    else:
        form = UserRegistrationForm()
    return render(request, 'UserRegistration.html', {'form': form})


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('password')  # Corrected key to match the form input name
        try:
            user = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            if user.status == "activated":
                request.session['id'] = user.id
                request.session['loggeduser'] = user.name
                return redirect('UserHome')  # Redirect to User Home after successful login
            else:
                messages.error(request, 'Your account is not activated.')
        except UserRegistrationModel.DoesNotExist:
            messages.error(request, 'Invalid Login ID or Password')
    return render(request, 'UserLogin.html')  # Ensure this is the correct template name


def UserHome(request):
    return render(request, 'users/UserHome.html')

from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
import os
from dotenv import load_dotenv
import google.generativeai as genai

from dotenv import load_dotenv
import os
import google.generativeai as genai

load_dotenv()  # Load .env file
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))  # Use the key

from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
import os
import google.generativeai as genai

# 🔐 Directly configuring API Key
genai.configure(api_key="AIzaSyAaptivQaIFF2WtEkkg-0vbpkBKdkq1CCs")

def ai_interact(request):
    response_text = ""
    uploaded_image_url = None

    if request.method == 'POST':
        user_text = request.POST.get('text_prompt', '')
        user_image = request.FILES.get('image_prompt')

        try:
            if user_image:
                # Use Gemini Vision model
                model = genai.GenerativeModel('models/gemini-2.5-flash')


                # Save image file
                fs = FileSystemStorage()
                filename = fs.save(user_image.name, user_image)

                # Fix potential tuple issue
                if isinstance(filename, tuple):
                    filename = filename[0]

                image_path = fs.path(filename)
                if isinstance(image_path, tuple):
                    image_path = image_path[0]

                uploaded_image_url = fs.url(filename)

                # Read image binary
                with open(image_path, "rb") as f:
                    image_data = f.read()

                image_part = {
                    "mime_type": user_image.content_type,
                    "data": image_data
                }

                # Prompt with both text and image
                final_prompt = [user_text, image_part] if user_text else [image_part]
                response = model.generate_content(final_prompt)

            else:
                # Text-only input
                model = genai.GenerativeModel('gemini-2.5-flash')
                user_text = user_text or "Hello! What can you do?"
                response = model.generate_content(user_text)

            response_text = response.text

        except Exception as e:
            response_text = f"❌ Error: {str(e)}"

    return render(request, 'users/generate.html', {
        'response_text': response_text,
        'uploaded_image_url': uploaded_image_url
    })

