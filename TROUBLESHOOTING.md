# PySmartAcademy Troubleshooting Guide

## Payment Issues

### "Failed to initialize payment. Please try again."

This error occurs when the payment system cannot connect to Paystack. Here's how to fix it:

#### Step 1: Verify Environment Variables

Check that your `.env` file exists and contains Paystack keys:

\`\`\`bash
cat .env
\`\`\`

You should see:
\`\`\`
PAYSTACK_SECRET_KEY=sk_test_...
PAYSTACK_PUBLIC_KEY=pk_test_...
\`\`\`

#### Step 2: Get Paystack API Keys

1. Go to https://dashboard.paystack.com
2. Log in to your account
3. Navigate to **Settings** → **API Keys & Webhooks**
4. Copy your **Test Secret Key** (starts with `sk_test_`)
5. Copy your **Test Public Key** (starts with `pk_test_`)

#### Step 3: Update .env File

Edit your `.env` file and paste the actual keys:

\`\`\`
PAYSTACK_SECRET_KEY=sk_test_abc123xyz789...
PAYSTACK_PUBLIC_KEY=pk_test_def456uvw012...
\`\`\`

**Important**: Remove any quotes around the keys!

#### Step 4: Restart Django Server

Stop the server (Ctrl+C) and restart:

\`\`\`bash
python manage.py runserver
\`\`\`

#### Step 5: Check Debug Output

When you try to make a payment, check the terminal for detailed error messages. Look for lines starting with `[v0]`.

### "Payment system is not configured"

This means the `PAYSTACK_SECRET_KEY` is missing or empty.

**Solution**: Follow Steps 1-4 above to add your Paystack keys.

### "Network error: Unable to connect to payment service"

This indicates a network connectivity issue.

**Solutions**:
- Check your internet connection
- Verify you can access https://api.paystack.co
- Check if a firewall is blocking the connection
- Try disabling VPN if you're using one

### Payment Verification Failed

If payment completes on Paystack but fails verification:

**Solutions**:
1. Check that the same `PAYSTACK_SECRET_KEY` is used for both initialization and verification
2. Verify your Paystack account is active
3. Check terminal output for specific error messages
4. Ensure the callback URL is accessible

## User Authentication Issues

### Cannot Login After Registration

**Solutions**:
- Verify email and password are correct
- Check if user account is active in admin panel
- Clear browser cookies and try again

### "User matching query does not exist"

**Solution**: Create a superuser account:
\`\`\`bash
python manage.py createsuperuser
\`\`\`

## Course Access Issues

### Cannot View Paid Course After Purchase

**Solutions**:
1. Check purchase status in admin panel (Payments → Purchases)
2. Verify purchase status is "completed"
3. Log out and log back in
4. Check that course is marked as "Published"

### YouTube Videos Not Loading

**Error**: "Error 153 - Video player configuration error" or video fails to load

This error occurs when YouTube cannot load the video in the embedded player. Here's how to fix it:

#### Common Causes:

1. **Invalid Video URL or ID**
   - The video URL format is incorrect
   - The video ID was not extracted properly

2. **Video Restrictions**
   - Video has been deleted or made private by owner
   - Video has embedding disabled
   - Video is age-restricted or region-locked

3. **Network Issues**
   - Slow or unstable internet connection
   - Firewall blocking YouTube embeds

#### Solutions:

**Step 1: Verify Video URL Format**

The system accepts multiple YouTube URL formats:
- Full URL: `https://www.youtube.com/watch?v=VIDEO_ID`
- Short URL: `https://youtu.be/VIDEO_ID`
- Embed URL: `https://www.youtube.com/embed/VIDEO_ID`
- Just the Video ID: `VIDEO_ID` (11 characters)

**Step 2: Test Video in Browser**

1. Copy the video URL from the lesson
2. Open it in a new browser tab
3. Check if the video plays normally
4. Look for any restrictions or error messages

**Step 3: Check Video Settings on YouTube**

If you own the video:
1. Go to YouTube Studio
2. Select the video
3. Go to **Settings** → **Advanced**
4. Ensure "Allow embedding" is checked
5. Set visibility to "Public" or "Unlisted" (not "Private")

**Step 4: Update Video URL in Admin**

1. Go to Django admin: http://127.0.0.1:8000/admin
2. Navigate to **Courses** → **Lessons**
3. Find the problematic lesson
4. Update the YouTube URL field with a valid URL or video ID
5. Save the lesson

**Step 5: Use Video ID Instead of Full URL**

For best results, use just the 11-character video ID:
- From `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
- Extract: `dQw4w9WgXcQ`
- Paste just the ID in the YouTube URL field

**Step 6: Test with a Known Working Video**

Try using this test video ID: `dQw4w9WgXcQ`

If this works, the issue is with your specific video URL.

#### Debugging Video Issues:

Check the browser console for errors:
1. Right-click on the page → Inspect
2. Go to Console tab
3. Look for YouTube-related errors
4. Common errors:
   - "Refused to display in a frame" = Embedding disabled
   - "Video unavailable" = Deleted or private
   - "Playback on other websites disabled" = Embedding restricted

#### Alternative Solutions:

If a specific video cannot be embedded:
1. **Use a different video** that allows embedding
2. **Re-upload the video** with embedding enabled
3. **Link to YouTube** instead of embedding (add a button to watch on YouTube)
4. **Contact video owner** to enable embedding

## Database Issues

### "no such table" Error

**Solution**: Run migrations:
\`\`\`bash
python manage.py makemigrations
python manage.py migrate
\`\`\`

### Database is Locked

**Solution**: Close all connections and restart:
\`\`\`bash
# Stop the server
# Delete db.sqlite3
rm db.sqlite3
# Recreate database
python manage.py migrate
python manage.py createsuperuser
\`\`\`

## Static Files Issues

### CSS Not Loading

**Solutions**:
1. Check that `DEBUG=True` in `.env` for development
2. Create static directory: `mkdir -p static`
3. Collect static files: `python manage.py collectstatic`
4. Clear browser cache

### Images Not Displaying

**Solutions**:
1. Create media directory: `mkdir -p media`
2. Check file permissions
3. Verify `MEDIA_URL` and `MEDIA_ROOT` in settings

## Installation Issues

### "No module named 'decouple'"

**Solution**: Install dependencies:
\`\`\`bash
pip install -r requirements.txt
\`\`\`

### "Python version not supported"

**Solution**: Use Python 3.8 or higher:
\`\`\`bash
python --version
\`\`\`

### Virtual Environment Issues

**Solution**: Recreate virtual environment:
\`\`\`bash
rm -rf venv
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
\`\`\`

## Common Error Messages

### "CSRF verification failed"

**Solution**: Clear browser cookies or use incognito mode

### "Port already in use"

**Solution**: Use a different port:
\`\`\`bash
python manage.py runserver 8080
\`\`\`

### "Permission denied"

**Solution**: Check file permissions:
\`\`\`bash
chmod -R 755 .
\`\`\`

## Getting Help

If you're still experiencing issues:

1. **Check terminal output** for detailed error messages
2. **Enable DEBUG mode** in `.env` to see full error traces
3. **Check Django logs** for specific errors
4. **Verify all environment variables** are set correctly
5. **Test with Paystack test cards** before using real cards

## Debug Checklist

Before reporting an issue, verify:

- [ ] Virtual environment is activated
- [ ] All dependencies are installed (`pip install -r requirements.txt`)
- [ ] `.env` file exists with correct values
- [ ] Database migrations are run (`python manage.py migrate`)
- [ ] Superuser account is created
- [ ] Paystack API keys are valid and active
- [ ] Internet connection is working
- [ ] Django server is running without errors
- [ ] Browser cache is cleared
- [ ] YouTube videos are public and allow embedding
- [ ] Video URLs are in correct format
