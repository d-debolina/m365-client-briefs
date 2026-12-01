import pathlib, sys

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
from classify import verdict, run  # noqa: E402


def row(**kw):
    base = dict(FolderPath="\\X", FolderClass="IPF.Note", SizeMB="100", MailEnabled="False", PrimarySmtp="",
                LastModified="2026-11-01", CustomRoles="False")
    base.update(kw)
    return base


def test_mail_enabled_goes_to_shared_mailbox():
    assert verdict(row(MailEnabled="True", PrimarySmtp="info@x.example"))[0] == "Shared mailbox"


def test_old_folder_is_archived_even_if_mail_enabled():
    assert verdict(row(MailEnabled="True", LastModified="2019-01-01"))[0] == "Archive"


def test_partial_access_goes_to_sharepoint():
    assert verdict(row(CustomRoles="True"))[0] == "SharePoint library"


def test_contacts_never_go_to_groups():
    assert verdict(row(FolderClass="IPF.Contact"))[0] == "Shared mailbox"


def test_every_address_is_kept():
    rows = run()
    smtp = [r for r in rows if r["PrimarySmtp"]]
    assert smtp and all(r["Target"] == "Shared mailbox" for r in smtp)
