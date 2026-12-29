from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
import requests
import smtplib
import random
import time
from email.message import EmailMessage

# =====================================
# LOAD ENVIRONMENT VARIABLES
# =====================================

load_dotenv()

CLOUDFLARE_API_TOKEN = os.getenv(
    "CLOUDFLARE_API_TOKEN"
)

CLOUDFLARE_ACCOUNT_ID = os.getenv(
    "CLOUDFLARE_ACCOUNT_ID"
)

MAIL_EMAIL = os.getenv("MAIL_USERNAME")
MAIL_APP_PASSWORD = os.getenv("MAIL_PASSWORD")

otp_storage = {}
# =====================================
# FLASK APP
# =====================================

app = Flask(__name__)

CORS(app)


# =====================================
# HOME
# =====================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({

        "status": "success",

        "message":
        "Lumora AI Backend is running!"

    })

# =====================================
# SEND OTP EMAIL
# =====================================

def send_otp_email(receiver_email, otp):

    message = EmailMessage()

    message["Subject"] = "Lumora AI - Password Reset OTP"
    message["From"] = MAIL_EMAIL
    message["To"] = receiver_email

    message.set_content(
        f"""
Hello,

Your Lumora AI password reset OTP is:

{otp}

This OTP is valid for 5 minutes.

If you did not request a password reset,
please ignore this email.

Regards,
Lumora AI Team
"""
    )

    with smtplib.SMTP("smtp.gmail.com", 587) as server:

        server.starttls()

        server.login(
            MAIL_EMAIL,
            MAIL_APP_PASSWORD
        )

        server.send_message(message)

        # =====================================
# SEND PASSWORD RESET OTP
# =====================================

@app.route("/send-otp", methods=["POST"])
def send_otp():

    try:

        data = request.get_json()

        if not data:

            return jsonify({
                "success": False,
                "message": "Invalid request."
            }), 400

        email = data.get(
            "email",
            ""
        ).strip().lower()

        if not email:

            return jsonify({
                "success": False,
                "message": "Email is required."
            }), 400

        if not MAIL_EMAIL or not MAIL_APP_PASSWORD:

            return jsonify({
                "success": False,
                "message": "Email configuration is missing."
            }), 500

        # Generate 6 digit OTP
        otp = str(
            random.randint(100000, 999999)
        )

        # Store OTP with expiry time
        otp_storage[email] = {

            "otp": otp,

            "expires": time.time() + 300

        }

        # Send email
        send_otp_email(
            email,
            otp
        )

        return jsonify({

            "success": True,

            "message":
            "OTP sent successfully to your email."

        })

    except Exception as e:

        print("OTP ERROR:")
        print(e)

        return jsonify({

            "success": False,

            "message":
            "Unable to send OTP."

        }), 500
# =====================================
# VERIFY OTP
# =====================================

@app.route("/verify-otp", methods=["POST"])
def verify_otp():

    try:

        data = request.get_json()

        email = data.get(
            "email",
            ""
        ).strip().lower()

        entered_otp = data.get(
            "otp",
            ""
        ).strip()

        if email not in otp_storage:

            return jsonify({

                "success": False,

                "message":
                "OTP not found or expired."

            }), 400

        stored_data = otp_storage[email]

        # Check expiry
        if time.time() > stored_data["expires"]:

            del otp_storage[email]

            return jsonify({

                "success": False,

                "message":
                "OTP expired. Please request a new OTP."

            }), 400

        # Check OTP
        if entered_otp != stored_data["otp"]:

            return jsonify({

                "success": False,

                "message":
                "Invalid OTP."

            }), 400

        # OTP verified
        del otp_storage[email]

        return jsonify({

            "success": True,

            "message":
            "OTP verified successfully."

        })

    except Exception as e:

        print("VERIFY OTP ERROR:")
        print(e)

        return jsonify({

            "success": False,

            "message":
            "OTP verification failed."

        }), 500
# =====================================
# GENERATE IMAGE
# =====================================

@app.route(
    "/generate-image",
    methods=["POST"]
)
def generate_image():

    try:

        # -------------------------------
        # Check Cloudflare credentials
        # -------------------------------

        if not CLOUDFLARE_API_TOKEN:

            return jsonify({

                "success": False,

                "message":
                "Cloudflare API token is missing."

            }), 500


        if not CLOUDFLARE_ACCOUNT_ID:

            return jsonify({

                "success": False,

                "message":
                "Cloudflare Account ID is missing."

            }), 500


        # -------------------------------
        # Get request data
        # -------------------------------

        data = request.get_json()

        if not data:

            return jsonify({

                "success": False,

                "message":
                "Invalid request."

            }), 400


        prompt = data.get(
            "prompt",
            ""
        ).strip()


        style = data.get(
            "style",
            "Realistic"
        )


        ratio = data.get(
            "ratio",
            "1:1"
        )


        # -------------------------------
        # Prompt validation
        # -------------------------------

        if not prompt:

            return jsonify({

                "success": False,

                "message":
                "Please enter a prompt."

            }), 400


        if len(prompt) > 2048:

            return jsonify({

                "success": False,

                "message":
                "Prompt is too long."

            }), 400


        # =================================
        # BASIC SAFETY FILTER
        # =================================

        blocked_words = [

            "porn",
            "pornography",
            "nude",
            "nudes",
            "nudity",
            "naked",
            "xxx",
            "sexual",
            "sex",
            "explicit",
            "genitals",
            "genital",
            "breast",
            "breasts",
            "penis",
            "vagina",
            "intercourse"

        ]


        lower_prompt = prompt.lower()


        for word in blocked_words:

            if word in lower_prompt:

                return jsonify({

                    "success": False,

                    "message":
                    "This prompt contains inappropriate content and cannot be generated."

                }), 400


        # =================================
        # STYLE PROMPT
        # =================================

        final_prompt = f"""
Create an image based closely on this user request:

{prompt}

Requested visual style:
{style}

Aspect ratio:
{ratio}

Instructions:
- Follow the requested subject accurately.
- Keep the main subject clearly visible.
- Do not add unrelated people, objects or scenes.
- Keep the image professional and appropriate.
- Do not generate nudity or explicit sexual content.
- Do not generate gore or disturbing content.
- Do not add unnecessary text or watermark.
"""


        # =================================
        # CLOUDFLARE AI ENDPOINT
        # =================================

        model = (
            "@cf/black-forest-labs/"
            "flux-1-schnell"
        )


        url = (
            "https://api.cloudflare.com/"
            "client/v4/accounts/"
            + CLOUDFLARE_ACCOUNT_ID
            + "/ai/run/"
            + model
        )


        # =================================
        # HEADERS
        # =================================

        headers = {

            "Authorization":
            "Bearer "
            + CLOUDFLARE_API_TOKEN,

            "Content-Type":
            "application/json"

        }


        # =================================
        # REQUEST BODY
        # =================================

        body = {

            "prompt": final_prompt,

            "steps": 4

        }


        # =================================
        # CALL CLOUDFLARE
        # =================================

        response = requests.post(

            url,

            headers=headers,

            json=body,

            timeout=120

        )


        # =================================
        # ERROR HANDLING
        # =================================

        if response.status_code != 200:

            print(
                "Cloudflare Error:"
            )

            print(
                response.status_code
            )

            print(
                response.text[:1000]
            )


            return jsonify({

                "success": False,

                "message":
                "Cloudflare AI image generation failed."

            }), 500


        # =================================
        # RESPONSE JSON
        # =================================

        result = response.json()


        if not result.get("success"):

            print(
                "Cloudflare API Error:"
            )

            print(result)


            return jsonify({

                "success": False,

                "message":
                "Cloudflare AI could not generate the image."

            }), 500


        # =================================
        # GET IMAGE
        # =================================

        image_base64 = (
            result.get("result", {})
            .get("image")
        )


        if not image_base64:

            return jsonify({

                "success": False,

                "message":
                "No image was returned by Cloudflare."

            }), 500


        # =================================
        # IMAGE DATA URI
        # =================================

        image_data = (
            "data:image/jpeg;base64,"
            + image_base64
        )


        # =================================
        # SUCCESS RESPONSE
        # =================================

        return jsonify({

            "success": True,

            "image":
            image_data,

            "prompt":
            prompt,

            "style":
            style,

            "ratio":
            ratio

        })


    # =================================
    # SERVER ERROR
    # =================================

    except requests.exceptions.Timeout:

        return jsonify({

            "success": False,

            "message":
            "Image generation timed out. Please try again."

        }), 504


    except Exception as e:

        print(
            "SERVER ERROR:"
        )

        print(e)


        return jsonify({

            "success": False,

            "message":
            "Something went wrong in the backend."

        }), 500


# =====================================
# RUN SERVER
# =====================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True

    )