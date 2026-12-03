from django import forms
from django.core.exceptions import ValidationError
from pathlib import Path
from django.conf import settings
import hashlib, subprocess, tempfile, zipfile, io

MAX_CV=5*1024*1024
def inspect_cv(upload):
    ext=Path(upload.name).suffix.lower()
    if ext not in {".pdf",".doc",".docx"} or not 0<upload.size<=MAX_CV:
        raise ValidationError("Upload a PDF, DOC or DOCX document up to 5 MB.")
    data=upload.read(MAX_CV+1)
    if len(data)>MAX_CV: raise ValidationError("Document exceeds 5 MB.")
    valid=(ext==".pdf" and data.startswith(b"%PDF-")) or (ext==".doc" and data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")))
    if ext==".docx":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                entries=z.infolist()
                names={i.filename for i in entries}
                valid=len(entries)<=500 and sum(i.file_size for i in entries)<=40*1024*1024 and {"[Content_Types].xml","word/document.xml"}.issubset(names) and not any("vbaproject" in n.lower() or "embeddings/" in n.lower() for n in names)
        except (ValueError,zipfile.BadZipFile): valid=False
    if not valid: raise ValidationError("Document format does not match its extension.")
    # Fail closed if scanning is unavailable. No private file persists in a web-accessible directory.
    try:
        with tempfile.NamedTemporaryFile(suffix=ext) as tmp:
            tmp.write(data);tmp.flush()
            result=subprocess.run([settings.CV_SCAN_COMMAND,"--no-summary",tmp.name],capture_output=True,timeout=30,check=False)
        if result.returncode!=0: raise ValidationError("Document could not pass security checks. Contact the recruitment team.")
    except (OSError,subprocess.TimeoutExpired):
        raise ValidationError("Document scanning is temporarily unavailable. Please try again later.")
    return data,ext,hashlib.sha256(data).hexdigest()

class ApplicationForm(forms.Form):
    name=forms.CharField(max_length=180,label="Full name")
    email=forms.EmailField(max_length=254)
    phone=forms.CharField(max_length=40)
    bio=forms.CharField(max_length=5000,widget=forms.Textarea)
    cv=forms.FileField(label="CV / resume (PDF, DOC or DOCX, maximum 5 MB)")
    consent=forms.BooleanField(label="I have read the privacy notice and agree to the processing described there.")
    website=forms.CharField(required=False,widget=forms.HiddenInput)
    def clean_website(self):
        if self.cleaned_data["website"]: raise ValidationError("Invalid submission.")
        return ""
    def clean_email(self): return self.cleaned_data["email"].strip().lower()
    def clean_cv(self): return inspect_cv(self.cleaned_data["cv"])

class EnquiryForm(forms.Form):
    name=forms.CharField(max_length=180)
    email=forms.EmailField(max_length=254)
    organisation=forms.CharField(max_length=200,required=False)
    subject=forms.CharField(max_length=200)
    message=forms.CharField(max_length=5000,widget=forms.Textarea)
    consent=forms.BooleanField(label="I have read the privacy notice and agree to the processing described there.")
    website=forms.CharField(required=False,widget=forms.HiddenInput)
    def clean_website(self):
        if self.cleaned_data["website"]: raise ValidationError("Invalid submission.")
        return ""
    def clean_email(self): return self.cleaned_data["email"].strip().lower()
