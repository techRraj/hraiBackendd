# backend/app/services/email_service.py
import sendgrid
from sendgrid.helpers.mail import Mail, Email, To, Content
from app.core.config import settings
import logging

log = logging.getLogger(__name__)


def _enabled() -> bool:
    return bool(settings.SENDGRID_API_KEY and settings.EMAIL_FROM)


def send_email(to: str, subject: str, html: str) -> None:
    """Send email via SendGrid API - reliable on Render free tier."""
    if not _enabled():
        print("🔍 EMAIL DISABLED: Missing SendGrid config", flush=True)
        return

    try:
        print(f"🔍 SENDING VIA SENDGRID to {to}", flush=True)
        
        message = Mail(
            from_email=Email(settings.EMAIL_FROM),
            to_emails=To(to),
            subject=subject,
            html_content=Content("text/html", html)
        )
        
        sg = sendgrid.SendGridAPIClient(api_key=settings.SENDGRID_API_KEY)
        response = sg.send(message)
        
        if response.status_code == 202:
            print(f"✅ EMAIL ACCEPTED BY SENDGRID for {to}", flush=True)
        else:
            print(f"❌ SENDGRID REJECTED: Status {response.status_code}", flush=True)
            
    except Exception as e:
        print(f"❌ SENDGRID FAILED: {type(e).__name__}: {str(e)}", flush=True)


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


# ... keep all your existing notify_* functions EXACTLY AS THEY ARE ...
# They call send_async(), which now calls send_email() using SendGrid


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