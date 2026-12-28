"""2.7.0 (#683): the staged setup saves every stage's choices in the one initialize request - all or nothing."""
import base64

from conftest import ADMIN, png_bytes


def _done(anon):
    me = anon.get("/api/auth/me").json()
    anon.csrf = me["csrf_token"]
    if me.get("mfa_pending") == "QUESTIONS":
        anon.setup_questions()


def test_every_stage_is_saved_and_audited(anon):
    anon.pre_csrf()
    body = {**ADMIN,
            "organization": {"address_line1": "12 Main St", "city": "Springfield", "state_region": "WI",
                             "postal_code": "53000", "phone": "608-555-0100", "email": "office@example.org",
                             "ein": "123456789"},
            "required_documentation": {"require_audit_signoff": False},
            "modules": {"fundraisers": True, "invoices": True, "checks": False, "donations": False},
            "backup_warning_days": 14, "admin_theme": "dark",
            "logo_png_base64": base64.b64encode(png_bytes((40, 20))).decode()}
    r = anon.post("/api/system/initialize", body)
    assert r.status_code == 200, r.text
    _done(anon)
    assert anon.get("/api/auth/me").json()["theme"] == "dark"        # the setup's Light/Dark choice
    org = anon.get("/api/system/organization").json()
    assert "name" in org, org
    assert org["name"] == ADMIN["workspace_name"] and org["ein"] == "12-3456789" and org["city"] == "Springfield"
    mods = anon.get("/api/system/modules").json()
    assert mods == {"fundraisers": True, "checks": False, "donations": False, "invoices": True}
    assert anon.get("/api/system/required-documentation").json()["require_audit_signoff"] is False
    assert anon.get("/api/system/organization/logos").json()["logos"]["full"] is not None
    acts = {e["action"] for e in anon.get("/api/audit-events?per_page=200").json()["items"]}
    assert {"SYSTEM_INITIALIZED", "ORGANIZATION_UPDATED", "MODULE_ENABLED", "BACKUP_WARNING_CHANGED"} <= acts


def test_a_bad_choice_saves_nothing(anon):
    anon.pre_csrf()
    r = anon.post("/api/system/initialize", {**ADMIN, "organization": {"ein": "12-34"}, "modules": {"invoices": True}})
    assert r.status_code == 422, r.text
    assert anon.get("/api/system/status").json()["initialized"] is False
    r = anon.post("/api/system/initialize", {**ADMIN, "logo_png_base64": "not base64!"})
    assert r.status_code == 422
    assert anon.get("/api/system/status").json()["initialized"] is False
    r = anon.post("/api/system/initialize", ADMIN)        # and it can still be set up; Light by default
    assert r.status_code == 200, r.text
    _done(anon)
    assert anon.get("/api/auth/me").json()["theme"] == "light"
