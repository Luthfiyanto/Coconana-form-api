# Google Form Integration Guide

This guide explains how to set up your FastAPI application to submit data to Google Forms.

## Understanding the Problem

Your original code had several issues:

1. **Wrong URL**: You used the form's view URL (`/viewform`) instead of the submission URL (`/formResponse`)
2. **Missing field mapping**: Google Forms use `entry.XXXXX` IDs, not field names
3. **Missing library**: `requests` wasn't installed (we now use `httpx` for async support)

## Step-by-Step Setup

### 1. Get Your Form's Submission URL

1. Open your Google Form in a browser
2. Right-click anywhere on the form and select **"View Page Source"** (or press `Ctrl+U`)
3. In the source code, search for `form action` (Ctrl+F)
4. You'll find something like:
   ```html
   <form action="https://docs.google.com/forms/d/e/YOUR_FORM_ID/formResponse" method="POST" target="hidden_iframe" id="ss-form"></form>
   ```
5. Copy the URL from the `action` attribute - this is your submission URL

### 2. Find Your Form's Entry IDs

Each field in your Google Form has a unique ID like `entry.123456789`. To find them:

1. In the same page source (from step 1), search for `entry.` (Ctrl+F)
2. You'll see entries like:
   ```html
   <input type="text" name="entry.123456789" value="" ... /> <input type="email" name="entry.987654321" value="" ... />
   ```
3. Note down each entry ID and what field it corresponds to

**Alternative method**:

1. Open your form
2. Right-click on a field and select "Inspect"
3. Look for the `name` attribute - it will be something like `entry.123456789`

### 3. Configure Your Application

Update `app/core/google_form_config.py`:

```python
class GoogleFormConfig(BaseSettings):
    # Update with your actual form submission URL
    GOOGLE_FORM_URL: str = "https://docs.google.com/forms/d/e/YOUR_ACTUAL_FORM_ID/formResponse"

    # Update with your actual entry IDs
    FIELD_MAPPING: Dict[str, str] = {
        "name": "entry.123456789",      # Replace with actual entry ID for name field
        "email": "entry.987654321",     # Replace with actual entry ID for email field
        "message": "entry.555555555",   # Replace with actual entry ID for message field
    }
```

### 4. Update Your Pydantic Model (if needed)

If your form has different fields, update the `GoogleFormSubmission` model in `app/main.py`:

```python
class GoogleFormSubmission(BaseModel):
    # Match these field names to the keys in FIELD_MAPPING
    your_field_name: Optional[str] = None
    another_field: Optional[str] = None
    # ... add all your form fields
```

### 5. Test Your Endpoint

#### Using the `/submit` endpoint (with field mapping):

```bash
curl -X POST http://localhost:8000/submit \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "message": "Hello World"
  }'
```

#### Using the `/submit-raw` endpoint (direct entry IDs):

```bash
curl -X POST http://localhost:8000/submit-raw \
  -H "Content-Type: application/json" \
  -d '{
    "entry.123456789": "John Doe",
    "entry.987654321": "john@example.com",
    "entry.555555555": "Hello World"
  }'
```

## Troubleshooting

### Common Issues:

1. **404 Error**: Wrong form URL (make sure it ends with `/formResponse`, not `/viewform`)
2. **200 OK but no data in form**: Wrong entry IDs (double-check each `entry.XXXXX` ID)
3. **CORS errors**: Make sure your form allows submissions from your domain
4. **Validation errors**: Some fields might be required in your form

### Testing Tips:

1. Start with the `/submit-raw` endpoint to verify your entry IDs are correct
2. Check your Google Form responses spreadsheet to confirm data is being received
3. Use browser developer tools to monitor network requests when testing

## Example: Complete Setup for a Contact Form

Let's say your Google Form has:

- Name field (entry.111111111)
- Email field (entry.222222222)
- Subject field (entry.333333333)
- Message field (entry.444444444)

**Configuration:**

```python
# app/core/google_form_config.py
GOOGLE_FORM_URL: str = "https://docs.google.com/forms/d/e/1FAIpQLSe6iGOEcCkVCWzr0NYZKY50t8TZNtP79UeTWRkAsTLqdhnbQw/formResponse"
FIELD_MAPPING: Dict[str, str] = {
    "name": "entry.111111111",
    "email": "entry.222222222",
    "subject": "entry.333333333",
    "message": "entry.444444444",
}

# app/main.py
class GoogleFormSubmission(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    subject: Optional[str] = None
    message: Optional[str] = None
```

**Test:**

```bash
curl -X POST http://localhost:8000/submit \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "email": "jane@example.com",
    "subject": "Test Subject",
    "message": "This is a test message"
  }'
```

## Important Notes

1. **Google Forms are public**: Anyone with the form URL can submit data
2. **No authentication**: The form submission doesn't require authentication
3. **Rate limiting**: Google may rate limit if you submit too many forms too quickly
4. **Data validation**: Google Forms will validate required fields on their end

## Next Steps

1. Find your actual form's entry IDs
2. Update the configuration in `app/core/google_form_config.py`
3. Test with the `/submit-raw` endpoint first
4. Then test with the `/submit` endpoint

If you still have issues, please provide:

- Your form's submission URL (the `/formResponse` URL)
- The entry IDs for your fields
- The exact error message you're getting
