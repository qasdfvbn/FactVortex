"""Publishing the same rendered MP4 to Instagram Reels and Facebook Reels (Meta Graph API).

YouTube stays in yt/upload.py. Everything here is independent per platform: a failure on
one platform never stops the others. Secrets come only from environment variables
(GitHub Secrets): META_ACCESS_TOKEN, FACEBOOK_PAGE_ID, INSTAGRAM_ACCOUNT_ID.
"""
