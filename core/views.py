
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import random
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import secrets
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils import timezone
from .models import GeneratedImage
import json
from django.contrib import messages

def home(request):
    return render(request, 'index.html')


def login_page(request):
    if request.method == 'POST':

        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('dashboard')

        return render(request, 'login.html', {
            'error': 'Invalid email or password!'
        })

    return render(request, 'login.html')



def register_page(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if password != confirm_password:
            return render(request, 'register.html', {
                'error': 'Passwords do not match!'
            })

        if User.objects.filter(username=email).exists():
            return render(request, 'register.html', {
                'error': 'Email already registered!'
            })

        first_name = full_name.split()[0]
        last_name = ' '.join(full_name.split()[1:])

        User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        return redirect('login')

    return render(request, 'register.html')

@login_required(login_url='login')
def dashboard_page(request):
    return render(request, 'dashboard.html')

@login_required(login_url='login')
def generator_page(request):
    return render(request, 'generator.html')

@login_required(login_url='login')
def history_page(request):

    images = GeneratedImage.objects.filter(
        user=request.user
    ).order_by('-created_at')

    history_data = []

    for image in images:
        history_data.append({
            'id': image.id,
            'image': image.image_url,
            'prompt': image.prompt or '',
            'style': image.style,
            'ratio': image.ratio,
            'date': image.created_at.strftime('%d/%m/%Y'),
            'time': image.created_at.strftime('%I:%M %p')
        })

    return render(request, 'history.html', {
        'images': history_data
    })


@login_required(login_url='login')
def settings_page(request):
    return render(request, 'settings.html')

@login_required(login_url='login')
def update_username(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()

        if username:
            request.user.first_name = username
            request.user.save()

    return redirect('settings')


@login_required(login_url='login')
def change_password(request):
    if request.method == 'POST':
        new_password = request.POST.get('new_password', '')

        if len(new_password) >= 6:
            request.user.set_password(new_password)
            request.user.save()
            logout(request)
            return redirect('login')

    return redirect('settings')

@login_required(login_url='login')
def delete_account(request):
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        return redirect('register')

    return redirect('settings')

def logout_page(request):
    logout(request)
    return redirect('login')

def send_otp(request):
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': 'Invalid request method.'
        }, status=405)

    email = request.POST.get('email', '').strip().lower()

    if not email:
        return JsonResponse({
            'success': False,
            'message': 'Please enter your email address.'
        }, status=400)

    try:
        User.objects.get(email=email)
    except User.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Email is not registered.'
        }, status=404)

    otp = str(secrets.randbelow(900000) + 100000)

    request.session['reset_email'] = email
    request.session['reset_otp'] = otp
    request.session['reset_otp_expiry'] = (
        timezone.now() + timedelta(minutes=3)
    ).timestamp()

    subject = 'Lumora AI - Password Reset Verification'

    text_content = f"""
Hello,

We received a request to reset your Lumora AI account password.

Your One-Time Password (OTP) is:

{otp}

This OTP is valid for 3 minutes only.

If you did not request this password reset, please ignore this email.

For your security, never share this OTP with anyone.

Thank you,
Lumora AI Team
"""

    html_content = f"""
    <div style="font-family:Arial,sans-serif;background:#f4f5f9;padding:30px;">
      <div style="max-width:500px;margin:auto;background:white;padding:30px;border-radius:12px;">
        <h2 style="color:#6548e8;text-align:center;">Lumora AI</h2>
        <h3>Password Reset Verification</h3>
        <p>Hello,</p>
        <p>We received a request to reset your Lumora AI account password.</p>
        <p>Your verification code is:</p>
        <div style="background:#f0edff;padding:18px;text-align:center;border-radius:8px;">
          <h1 style="letter-spacing:8px;color:#6548e8;">{otp}</h1>
        </div>
        <p><b>This OTP expires in 3 minutes.</b></p>
        <p>If you did not request this, please ignore this email.</p>
        <p style="color:#777;font-size:13px;">For your security, never share this OTP with anyone.</p>
        <hr>
        <p style="text-align:center;color:#888;font-size:12px;">© Lumora AI. All rights reserved.</p>
      </div>
    </div>
    """

    message = EmailMultiAlternatives(
        subject,
        text_content,
        settings.DEFAULT_FROM_EMAIL,
        [email]
    )

    message.attach_alternative(html_content, 'text/html')
    message.send()

    return JsonResponse({
        'success': True,
        'message': 'OTP sent successfully. Please check your email.'
    })

def verify_otp(request):
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': 'Invalid request method.'
        }, status=405)

    email = request.POST.get('email', '').strip().lower()
    otp = request.POST.get('otp', '').strip()

    expiry = request.session.get('reset_otp_expiry')

    if not expiry or timezone.now().timestamp() > float(expiry):
        request.session.pop('reset_otp', None)
        request.session.pop('reset_otp_expiry', None)
        request.session.pop('otp_verified', None)

        return JsonResponse({
            'success': False,
            'message': 'OTP expired. Please request a new OTP.'
        }, status=400)

    if (
        email == request.session.get('reset_email')
        and otp == request.session.get('reset_otp')
    ):
        request.session['otp_verified'] = True

        return JsonResponse({
            'success': True,
            'message': 'OTP verified successfully.'
        })

    return JsonResponse({
        'success': False,
        'message': 'Invalid OTP. Please try again.'
    }, status=400)

def reset_password(request):
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': 'Invalid request method.'
        }, status=405)

    if not request.session.get('otp_verified'):
        return JsonResponse({
            'success': False,
            'message': 'Please verify OTP first.'
        }, status=403)

    new_password = request.POST.get('new_password', '')

    if len(new_password) < 6:
        return JsonResponse({
            'success': False,
            'message': 'Password must contain at least 6 characters.'
        }, status=400)

    email = request.session.get('reset_email')

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'User not found.'
        }, status=404)

    user.set_password(new_password)
    user.save()

    request.session.pop('reset_email', None)
    request.session.pop('reset_otp', None)
    request.session.pop('otp_verified', None)

    return JsonResponse({
        'success': True,
        'message': 'Password reset successfully.'
    })

@login_required(login_url='login')
@require_POST
def save_generated_image(request):

    try:
        data = json.loads(request.body or '{}')

        image = data.get('image')

        if not image:
            return JsonResponse({
                'success': False,
                'message': 'Image data is missing.'
            }, status=400)

        GeneratedImage.objects.create(
            user=request.user,
            image_url=image,
            prompt=data.get('prompt', ''),
            style=data.get('style', ''),
            ratio=data.get('ratio', '')
        )

        return JsonResponse({
            'success': True,
            'message': 'Image saved successfully!'
        })

    except (json.JSONDecodeError, TypeError, ValueError):
        return JsonResponse({
            'success': False,
            'message': 'Invalid image data.'
        }, status=400)

@login_required(login_url='login')
@require_POST
def delete_generated_image(request, image_id):

    image = GeneratedImage.objects.filter(
        id=image_id,
        user=request.user
    ).first()

    if not image:
        return JsonResponse({
            'success': False,
            'message': 'Image not found.'
        }, status=404)

    image.delete()

    return JsonResponse({
        'success': True,
        'message': 'Image deleted successfully.'
    })


@login_required(login_url='login')
@require_POST
def clear_generated_images(request):

    GeneratedImage.objects.filter(
        user=request.user
    ).delete()

    return JsonResponse({
        'success': True,
        'message': 'History cleared successfully.'
    })

@login_required(login_url='login')
def history_page(request):
    qs = GeneratedImage.objects.filter(user=request.user).order_by('-created_at')

    images = []
    for img in qs:
        local_dt = timezone.localtime(img.created_at) if img.created_at else None
        images.append({
            'id': img.id,
            'image': img.image_url,
            'prompt': img.prompt,
            'style': img.style,
            'ratio': img.ratio,
            'date': local_dt.strftime('%d %b %Y') if local_dt else '',
            'time': local_dt.strftime('%I:%M %p') if local_dt else '',
        })

    return render(request, 'history.html', {
        'images': images
    })


@login_required(login_url='login')
@require_POST
def delete_generated_image(request, image_id):
    try:
        image = GeneratedImage.objects.get(
            id=image_id,
            user=request.user
        )
        image.delete()

        return JsonResponse({
            'success': True,
            'message': 'Image deleted successfully!'
        })

    except GeneratedImage.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Image not found.'
        }, status=404)


@login_required(login_url='login')
@require_POST
def clear_generated_images(request):
    GeneratedImage.objects.filter(user=request.user).delete()

    return JsonResponse({
        'success': True,
        'message': 'All history cleared successfully!'
    })


@require_POST
def chatbot_api(request):
    try:
        data = json.loads(request.body or '{}')
        user_msg = data.get('message', '').strip().lower()
    except (json.JSONDecodeError, TypeError):
        return JsonResponse({'reply': 'Invalid message format.'}, status=400)

    support_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'support@ailumora3@gmail.com')

    # Default menu options (clickable buttons on frontend)
    main_menu = [
        {"label": "🎨 Image Generator", "value": "generator"},
        {"label": "🕒 My History", "value": "history"},
        {"label": "💎 Credits & Usage", "value": "credits"},
        {"label": "📧 Help & Feedback", "value": "help"}
    ]
        # Default menu options (clickable buttons on frontend)
    if request.user.is_authenticated:
        main_menu = [
            {"label": "🎨 Image Generator", "url": "/dashboard/"},
            {"label": "🕒 My History", "url": "/history/"},
            {"label": "💎 Credits & Usage", "value": "credits"},
            {"label": "📧 Help & Feedback", "value": "help"}
        ]
    else:
        main_menu = [
            {"label": "🔐 Login to Continue", "url": "/login/"},
            {"label": "📝 Create Account", "url": "/register/"},
            {"label": "📧 Help & Feedback", "value": "help"}
        ]


    # Greetings / Menu
    if any(word in user_msg for word in ['hi', 'hello', 'hey', 'menu', 'start', 'vanakkam']):
        return JsonResponse({
            'reply': (
                "Vanakkam! Welcome to **Lumora AI** 👋\n"
                "Below are the things I can help you with. Click an option or type your question:"
            ),
            'options': main_menu
        })

    # Image Generator
    elif any(word in user_msg for word in ['generator', 'generate', 'image', 'create', 'photo']):
        return JsonResponse({
            'reply': (
                "🎨 **AI Image Generator:**\n"
                "Go to the Dashboard, enter your prompt, choose a **Style** & **Aspect Ratio**, "
                "and click **Generate Image**.\n"
                "Each image costs **10 credits**."
            ),
            'options': [
                {"label": "🏠 Go to Dashboard", "url": "/dashboard/"},
                {"label": "📋 Main Menu", "value": "menu"}
            ]
        })

    # History
    elif any(word in user_msg for word in ['history', 'saved', 'old', 'previous', 'download']):
        return JsonResponse({
            'reply': (
                "🕒 **Generation History:**\n"
                "Every image you generate is saved to your account automatically. "
                "You can search, download, or delete them anytime from the History page."
            ),
            'options': [
                {"label": "🕒 Open History", "url": "/history/"},
                {"label": "📋 Main Menu", "value": "menu"}
            ]
        })

    # Credits
    elif any(word in user_msg for word in ['credit', 'credits', 'cost', 'price', 'balance']):
        return JsonResponse({
            'reply': (
                "💎 **Credits & Usage:**\n"
                "• New accounts start with **850 credits**.\n"
                "• Each AI image generation uses **10 credits**.\n"
                "• You can check your balance on the Dashboard stats card."
            ),
            'options': [
                {"label": "📋 Main Menu", "value": "menu"}
            ]
        })

       # Help / Feedback / Mail
    elif any(word in user_msg for word in ['help', 'support', 'feedback', 'mail', 'email', 'contact', 'issue', 'bug']):
        return JsonResponse({
            'reply': (
                "📧 **Help, Questions & Feedback:**\n"
                f"Have a question, bug report, or feedback? Send us an email anytime at **{support_email}** "
                "and our team will get back to you!"
            ),
            'options': [
                {
                    "label": "✉️ Send Email",
                    "url": f"https://mail.google.com/mail/?view=cm&fs=1&to={support_email}&su=Lumora%20AI%20Feedback%20%2F%20Help"
                },
                {"label": "📋 Main Menu", "value": "menu"}
            ]
        })


    # Settings / Password
    elif any(word in user_msg for word in ['setting', 'settings', 'password', 'account', 'profile', 'reset']):
        return JsonResponse({
            'reply': (
                "⚙️ **Account & Settings:**\n"
                "You can update your name, change your password, or delete your account from the Settings page."
            ),
            'options': [
                {"label": "⚙️ Open Settings", "url": "/settings/"},
                {"label": "📋 Main Menu", "value": "menu"}
            ]
        })

    # Fallback response
    else:
        return JsonResponse({
            'reply': (
                "Sorry, I didn't quite catch that! 😅\n"
                "Choose an option below or type **Hi** to see the full menu:"
            ),
            'options': main_menu
        })

def select_plan(request):
    if request.method == 'POST':
        plan = request.POST.get('plan', 'Starter')
        messages.success(request, f"🚀 {plan} Plan selected! Welcome to Lumora AI.")
        return redirect('home')
    return redirect('home')

from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect

def subscribe_newsletter(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if email:
            try:
                subject = 'Welcome to Lumora AI! 🚀'
                from_email = settings.DEFAULT_FROM_EMAIL
                to_email = [email]

                # Plain text fallback (email HTML support pannadha devices-ku)
                text_content = (
                    'Welcome to Lumora AI!\n\n'
                    'Thank you for subscribing to the Lumora AI newsletter. '
                    'You will now receive the latest AI updates, features, and tips directly in your inbox.\n\n'
                    'Best regards,\nTeam Lumora AI'
                )

                # Stylish Dark-Neon HTML Email Template
                html_content = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                </head>
                <body style="margin:0; padding:0; background-color:#070a13; font-family:'Segoe UI', Arial, sans-serif; color:#e2e8f0;">
                    <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#070a13; padding:40px 15px;">
                        <tr>
                            <td align="center">
                                <!-- Main Card -->
                                <table width="100%" cellpadding="0" cellspacing="0" style="max-width:560px; background-color:#0f172a; border:1px solid #00e5ff; border-radius:16px; overflow:hidden; box-shadow:0 0 25px rgba(0,229,255,0.2);">
                                    
                                    <!-- Gradient Header -->
                                    <tr>
                                        <td align="center" style="background:linear-gradient(90deg, #00d2ff 0%, #6c5ce7 100%); padding:30px 20px;">
                                            <h1 style="margin:0; color:#ffffff; font-size:28px; letter-spacing:1px;">
                                                Lumora <span style="color:#070a13;">AI</span>
                                            </h1>
                                            <p style="margin:8px 0 0; color:#f1f5f9; font-size:14px; letter-spacing:0.5px;">
                                                Next Generation AI Platform
                                            </p>
                                        </td>
                                    </tr>

                                    <!-- Body Content -->
                                    <tr>
                                        <td style="padding:35px 30px; text-align:center;">
                                            <div style="font-size:42px; margin-bottom:15px;">🚀</div>
                                            <h2 style="margin:0 0 15px; color:#00e5ff; font-size:22px;">
                                                Welcome to the Community!
                                            </h2>
                                            <p style="margin:0 0 20px; color:#cbd5e1; font-size:15px; line-height:1.6;">
                                                Thank you for subscribing to the <strong style="color:#ffffff;">Lumora AI</strong> newsletter with
                                                <span style="color:#00e5ff;">{email}</span>.
                                            </p>
                                            <p style="margin:0 0 28px; color:#94a3b8; font-size:14px; line-height:1.6;">
                                                You're now on the list to get early access to new AI features, image generation tips, exclusive updates, and platform news straight to your inbox.
                                            </p>

                                            <!-- Highlight Box -->
                                            <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#1e293b; border-left:4px solid #6c5ce7; border-radius:8px; margin-bottom:30px;">
                                                <tr>
                                                    <td style="padding:15px 20px; text-align:left; font-size:13px; color:#e2e8f0;">
                                                        <strong style="color:#00e5ff;">✨ What you'll get:</strong><br>
                                                        • New AI tools &amp; feature announcements<br>
                                                        • Pro tips for stunning AI prompts<br>
                                                        • Priority updates from Team Lumora AI
                                                    </td>
                                                </tr>
                                            </table>

                                            <!-- Call To Action Button -->
                                            <a href="http://127.0.0.1:8000/" style="display:inline-block; background:linear-gradient(90deg, #00d2ff, #6c5ce7); color:#ffffff; text-decoration:none; padding:13px 32px; border-radius:25px; font-size:15px; font-weight:600; letter-spacing:0.5px;">
                                                Explore Lumora AI →
                                            </a>
                                        </td>
                                    </tr>

                                    <!-- Footer -->
                                    <tr>
                                        <td style="background-color:#0b1120; padding:20px; text-align:center; border-top:1px solid #1e293b;">
                                            <p style="margin:0; color:#64748b; font-size:12px;">
                                                © 2026 Lumora AI. All Rights Reserved.
                                            </p>
                                            <p style="margin:6px 0 0; color:#475569; font-size:11px;">
                                                You received this email because you subscribed on our website.
                                            </p>
                                        </td>
                                    </tr>

                                </table>
                            </td>
                        </tr>
                    </table>
                </body>
                </html>
                """

                msg = EmailMultiAlternatives(subject, text_content, from_email, to_email)
                msg.attach_alternative(html_content, "text/html")
                msg.send()

                messages.success(
                    request,
                    f"🎉 Subscribed! We have sent a welcome email to {email}."
                )
            except Exception as e:
                print("Email Error:", e)
                messages.warning(
                    request,
                    "Subscription saved, but we couldn't send the email right now. Please check email settings."
                )
        else:
            messages.warning(request, "Please enter a valid email address.")
    return redirect('home')

   
