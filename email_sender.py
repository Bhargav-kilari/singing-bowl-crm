# =============================================================================
# email_sender.py — Singing Bowl Outreach CRM
# Gmail SMTP email sending with professional template
# =============================================================================

import smtplib
import os
from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

# Load credentials from environment variables
GMAIL_USER     = os.environ.get("GMAIL_USER", "")
GMAIL_PASSWORD = os.environ.get("GMAIL_PASSWORD", "")   # Gmail App Password
SENDER_NAME    = os.environ.get("SENDER_NAME", "Singing Bowl Co.")
PDF_PATH       = os.environ.get("PDF_ATTACHMENT_PATH", "")  # Optional PDF path


def build_email_html(company_name: str, platform: str) -> str:
    """
    Builds a professional HTML outreach email body.

    Parameters:
        company_name (str): The name of the recipient company
        platform     (str): The platform where the lead was found

    Returns:
        str: Rendered HTML string for the email body
    """
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Partnership Opportunity</title>
  <style>
    body {{
      font-family: 'Segoe UI', Arial, sans-serif;
      background: linear-gradient(145deg, #dbeafe, #d1fae5);
      margin: 0;
      padding: 0;
      color: #0f172a;
    }}
    .container {{
      max-width: 620px;
      margin: 30px auto;
      background: rgba(255,255,255,0.88);
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 8px 32px rgba(6,201,176,0.15), 0 2px 8px rgba(0,0,0,0.06);
      border: 1px solid rgba(255,255,255,0.9);
    }}
    .header {{
      background: linear-gradient(135deg, #0ea5e9 0%, #06c9b0 50%, #3b82f6 100%);
      padding: 36px 40px;
      text-align: center;
    }}
    .header h1 {{
      color: #ffffff;
      font-size: 24px;
      margin: 0 0 6px;
      font-weight: 700;
      letter-spacing: 1px;
    }}
    .header p {{
      color: rgba(255,255,255,0.85);
      font-size: 13px;
      margin: 0;
    }}
    .body {{
      padding: 36px 40px;
    }}
    .greeting {{
      font-size: 16px;
      font-weight: 600;
      color: #0f172a;
      margin-bottom: 16px;
    }}
    p {{
      font-size: 14px;
      line-height: 1.8;
      color: #334155;
      margin-bottom: 16px;
    }}
    .highlight-box {{
      background: linear-gradient(135deg, rgba(6,201,176,0.08), rgba(59,130,246,0.08));
      border-left: 4px solid #06c9b0;
      border-radius: 8px;
      padding: 16px 20px;
      margin: 24px 0;
      border: 1px solid rgba(6,201,176,0.20);
    }}
    .highlight-box p {{
      margin: 6px 0;
      color: #0f4c3a;
      font-size: 13px;
    }}
    .highlight-box p strong {{
      color: #04a890;
    }}
    .cta-button {{
      display: inline-block;
      background: linear-gradient(135deg, #06c9b0, #3b82f6);
      color: #ffffff;
      text-decoration: none;
      padding: 14px 32px;
      border-radius: 8px;
      font-weight: 700;
      font-size: 14px;
      margin: 8px 0 24px;
      letter-spacing: 0.5px;
      box-shadow: 0 4px 16px rgba(6,201,176,0.35);
    }}
    .footer {{
      background: rgba(6,201,176,0.05);
      border-top: 1px solid rgba(6,201,176,0.15);
      padding: 24px 40px;
      text-align: center;
    }}
    .footer p {{
      font-size: 12px;
      color: #64748b;
      margin: 4px 0;
    }}
    .footer strong {{
      color: #04a890;
    }}
    .divider {{
      height: 1px;
      background: rgba(6,201,176,0.12);
      margin: 24px 0;
    }}
  </style>
</head>
<body>
  <div class="container">

    <!-- Header -->
    <div class="header">
      <h1>🎵 Singing Bowl Co.</h1>
      <p>Premium Handcrafted Tibetan Singing Bowls</p>
    </div>

    <!-- Body -->
    <div class="body">
      <p class="greeting">Dear {company_name} Team,</p>

      <p>
        I hope this message finds you in great spirits! My name is <strong>{SENDER_NAME}</strong>,
        and I am reaching out from <strong>Singing Bowl Co.</strong> — a premium supplier of
        authentic, handcrafted Tibetan singing bowls sourced directly from Nepal and India.
      </p>

      <p>
        I came across your wonderful business on <strong>{platform}</strong> and was truly
        impressed by the quality of your offerings and the genuine community you've built around
        wellness and mindfulness.
      </p>

      <div class="highlight-box">
        <p><strong>🎶 Why partner with us?</strong></p>
        <p>✅ Premium hand-hammered singing bowls in 7 sizes</p>
        <p>✅ Wholesale pricing with flexible MOQ (minimum order qty)</p>
        <p>✅ Fully customizable packaging for your brand</p>
        <p>✅ Sourced ethically from Himalayan artisans</p>
        <p>✅ Ideal for meditation, yoga, sound healing & retail stores</p>
      </div>

      <p>
        We believe that <strong>{company_name}</strong> would be an excellent fit for our
        partnership program. Our singing bowls have helped hundreds of meditation and wellness
        businesses enhance their product lineup and increase customer satisfaction.
      </p>

      <p>
        I have attached our <strong>full product catalog and presentation</strong> for your review.
        It includes pricing tiers, product photography, and testimonials from our existing partners.
      </p>

      <p style="text-align:center; margin-top: 28px;">
        <a href="mailto:{GMAIL_USER}" class="cta-button">💬 Reply to Discuss Partnership</a>
      </p>

      <div class="divider"></div>

      <p>
        I would love to schedule a quick 15-minute call at your convenience to explore how we
        can work together. Please feel free to reply to this email or reach out directly.
      </p>

      <p>
        Looking forward to the opportunity to collaborate with you!
      </p>

      <p>
        Warm regards,<br>
        <strong>{SENDER_NAME}</strong><br>
        <em>Business Development | Singing Bowl Co.</em><br>
        📧 {GMAIL_USER}
      </p>
    </div>

    <!-- Footer -->
    <div class="footer">
      <p><strong>Singing Bowl Co.</strong> | Premium Himalayan Wellness Products</p>
      <p>This email was sent as a business outreach. To unsubscribe, simply reply with "Unsubscribe".</p>
    </div>

  </div>
</body>
</html>
"""


def build_email_plain(company_name: str, platform: str) -> str:
    """
    Builds a plain-text fallback version of the outreach email.
    """
    return f"""
Dear {company_name} Team,

I hope this message finds you well!

My name is {SENDER_NAME}, from Singing Bowl Co. — a premium supplier of authentic, handcrafted Tibetan singing bowls sourced directly from Nepal and India.

I came across your business on {platform} and was impressed by your work in the wellness space.

WHY PARTNER WITH US?
- Premium hand-hammered singing bowls in multiple sizes
- Wholesale pricing with flexible minimum order quantities
- Customizable branding and packaging
- Ethically sourced from Himalayan artisans
- Perfect for meditation, yoga, and sound healing businesses

I have attached our full product catalog and presentation for your review.

I would love to connect for a quick 15-minute call to explore partnership opportunities!

Please reply to this email at your convenience.

Warm regards,
{SENDER_NAME}
Business Development | Singing Bowl Co.
Email: {GMAIL_USER}
"""


def send_outreach_email(recipient_email: str, company_name: str, platform: str) -> tuple:
    """
    Sends a professional HTML outreach email via Gmail SMTP.

    Parameters:
        recipient_email (str): The recipient's email address
        company_name    (str): The name of the recipient company
        platform        (str): Platform where lead was discovered

    Returns:
        tuple: (success: bool, message: str)
    """
    # Check credentials are configured
    if not GMAIL_USER or not GMAIL_PASSWORD:
        return False, "Gmail credentials not configured. Please set GMAIL_USER and GMAIL_PASSWORD in your .env file."

    try:
        # Build the MIME multipart message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🎵 Partnership Opportunity — Premium Singing Bowls for {company_name}"
        msg["From"]    = f"{SENDER_NAME} <{GMAIL_USER}>"
        msg["To"]      = recipient_email

        # Attach plain text and HTML parts
        plain_part = MIMEText(build_email_plain(company_name, platform), "plain")
        html_part  = MIMEText(build_email_html(company_name, platform), "html")

        # The HTML part is added last (email clients prefer the last defined format)
        msg.attach(plain_part)
        msg.attach(html_part)

        # Attach PDF presentation if the file path is configured and exists
        if PDF_PATH and os.path.isfile(PDF_PATH):
            with open(PDF_PATH, "rb") as pdf_file:
                pdf_attachment = MIMEApplication(pdf_file.read(), _subtype="pdf")
                pdf_filename   = os.path.basename(PDF_PATH)
                pdf_attachment.add_header(
                    "Content-Disposition",
                    "attachment",
                    filename=pdf_filename
                )
                msg.attach(pdf_attachment)

        # Connect to Gmail SMTP and send
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_PASSWORD)
            server.send_message(msg)

        print(f"[EMAIL] Successfully sent to {recipient_email} ({company_name})")
        return True, "Email sent successfully!"

    except smtplib.SMTPAuthenticationError:
        error_msg = "Gmail authentication failed. Please check your email and App Password."
        print(f"[EMAIL ERROR] {error_msg}")
        return False, error_msg

    except smtplib.SMTPException as e:
        error_msg = f"SMTP error occurred: {str(e)}"
        print(f"[EMAIL ERROR] {error_msg}")
        return False, error_msg

    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(f"[EMAIL ERROR] {error_msg}")
        return False, error_msg
