# backend/app/services/email_service.py
import smtplib
import logging
from email.mime.text import MIMEText
from app.core.config import settings

log = logging.getLogger(__name__)


def _enabled() -> bool:
    """Check if SMTP credentials are configured."""
    return bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)


def send_email(to: str, subject: str, html: str) -> None:
    """
    Synchronous email sender using stdlib smtplib.
    Reliable on Render free tier - no event loop dependencies.
    """
    if not _enabled():
        print("🔍 EMAIL DISABLED: Missing SMTP config", flush=True)
        return

    msg = MIMEText(html, 'html')
    msg['Subject'] = subject
    msg['From'] = f"HRMS AI <{settings.SMTP_USER}>"
    msg['To'] = to

    try:
        print(f"🔍 CONNECTING: {settings.SMTP_HOST}:{settings.SMTP_PORT}", flush=True)

        # Use SMTP_SSL for port 465, regular SMTP + starttls for 587
        if settings.SMTP_PORT == 465:
            server = smtplib.SMTP_SSL(
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                timeout=30
            )
        else:
            server = smtplib.SMTP(
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                timeout=30
            )
            server.starttls()

        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USER, [to], msg.as_string())
        server.quit()

        print(f"✅ EMAIL SENT SUCCESSFULLY to {to}", flush=True)

    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ AUTH FAILED: Invalid App Password or 2FA issue", flush=True)
    except smtplib.SMTPConnectError as e:
        print(f"❌ CONNECTION FAILED: Check host/port/firewall", flush=True)
    except smtplib.SMTPRecipientsRefused as e:
        print(f"❌ RECIPIENT REFUSED: {e.recipients}", flush=True)
    except Exception as e:
        print(f"❌ EMAIL FAILED: {type(e).__name__}: {str(e)}", flush=True)


def send_async(to: str, subject: str, html: str) -> None:
    """Wrapper to maintain existing function signature."""
    send_email(to, subject, html)


def _wrap(title: str, body: str) -> str:
    """Wraps content in a professional HTML template."""
    return f"""
    <div style="font-family: Inter, Arial, sans-serif; background: #f7f8fa; padding: 32px;">
      <div style="max-width: 560px; margin: auto; background: #fff; border: 1px solid #dfe3e8; border-radius: 8px; overflow: hidden;">
        <div style="background: #2248d6; color: #fff; padding: 16px 24px; font-weight: 600; font-size: 18px;">
            {title}
        </div>
        <div style="padding: 24px; color: #343a45; font-size: 14px; line-height: 1.6;">
            {body}
        </div>
        <div style="padding: 12px 24px; background: #f7f8fa; font-size: 11px; color: #6b7483; text-align: center;">
          Automated message from {settings.APP_NAME}.
        </div>
      </div>
    </div>
    """


def notify_leave_submitted(employee_email: str, employee_name: str, leave_type: str, start: str, end: str) -> None:
    send_async(
        employee_email,
        "Leave request received",
        _wrap("Leave request received", f"""
          <p>Hi {employee_name},</p>
          <p>Your <strong>{leave_type}</strong> leave from <strong>{start}</strong> to <strong>{end}</strong> has been received and is pending approval.</p>
          <p><a href="{settings.APP_PUBLIC_URL}/me/leave" style="color: #2248d6; text-decoration: none;">View your requests</a></p>
        """),
    )


def notify_leave_decided(
    employee_email: str, employee_name: str, decision: str, leave_type: str, start: str, end: str
) -> None:
    colour = "#059669" if decision == "approved" else "#dc2626"
    send_async(
        employee_email,
        f"Leave {decision}",
        _wrap(f"Leave {decision}", f"""
          <p>Hi {employee_name},</p>
          <p>Your <strong>{leave_type}</strong> leave from <strong>{start}</strong> to <strong>{end}</strong>
          has been <strong style="color:{colour}">{decision}</strong>.</p>
          <p><a href="{settings.APP_PUBLIC_URL}/me/leave" style="color: #2248d6; text-decoration: none;">View details</a></p>
        """),
    )


def notify_payroll_paid(employee_email: str, employee_name: str, period: str, net: float, currency: str) -> None:
    send_async(
        employee_email,
        f"Payslip available for {period}",
        _wrap("Payslip available", f"""
          <p>Hi {employee_name},</p>
          <p>Your payslip for <strong>{period}</strong> is now available.</p>
          <p>Net pay: <strong>{currency} {net:,.2f}</strong></p>
          <p><a href="{settings.APP_PUBLIC_URL}/me/payslips" style="color: #2248d6; text-decoration: none;">View payslip</a></p>
        """),
    )


def notify_password_reset(to_email: str, new_password: str) -> None:
    send_async(
        to_email,
        "Your password was reset",
        _wrap("Password reset", f"""
          <p>Your password has been reset by an administrator.</p>
          <p>New temporary password: <code style="background: #eee; padding: 2px 5px; border-radius: 4px;">{new_password}</code></p>
          <p>Please sign in and change it immediately.</p>
        """),
    )