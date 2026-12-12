# backend/app/services/email_service.py
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from email.message import EmailMessage
import aiosmtplib
from app.core.config import settings

log = logging.getLogger(__name__)

# Dedicated thread pool for background email tasks
_executor = ThreadPoolExecutor(max_workers=2)


def _enabled() -> bool:
    """Check if SMTP credentials are configured."""
    return bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)


# backend/app/services/email_service.py - INSIDE _send()
async def _send(to: str, subject: str, html: str) -> None:
    if not _enabled():
        print(f"🔍 EMAIL DEBUG: Disabled. Would have sent '{subject}' to {to}", flush=True)
        return
    
    msg = EmailMessage()
    msg["From"] = f"HRMS AI <{settings.SMTP_USER}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content("This email requires an HTML-capable client.")
    msg.add_alternative(html, subtype="html")

    try:
        print(f"🔍 EMAIL DEBUG: Connecting to {settings.SMTP_HOST}:{settings.SMTP_PORT}...", flush=True)
        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=settings.SMTP_USE_TLS,
            timeout=30  # ✅ Add explicit timeout to prevent infinite hang
        )
        print(f"✅ EMAIL DEBUG: SMTP ACCEPTED email to {to}", flush=True)
    except aiosmtplib.SMTPRecipientsRefused as e:
        print(f"❌ EMAIL DEBUG: GMAIL REJECTED recipient {to}: {e.recipients}", flush=True)
    except Exception as e:
        print(f"❌ EMAIL DEBUG: SMTP FAILED: {type(e).__name__}: {str(e)}", flush=True)

def send_async(to: str, subject: str, html: str) -> None:
    """
    Reliable background sender. Uses a thread pool to ensure 
    the async task executes fully and logs its result.
    """
    if not _enabled():
        log.info("Email disabled — would have sent '%s' to %s", subject, to)
        return
        
    def _run_in_thread():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_send(to, subject, html))
        except Exception as e:
            log.error(f"❌ Email background task crashed: {e}")
        finally:
            loop.close()

    # Submit to thread pool so it never blocks the API response
    _executor.submit(_run_in_thread)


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