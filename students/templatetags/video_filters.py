"""
Template filters for video URL conversion
"""
import re
from django import template

register = template.Library()


@register.filter
def youtube_embed(url):
    """
    Convert YouTube watch URLs to embed URLs
    Handles:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID (already embed format)
    """
    if not url:
        return url
    
    # If already an embed URL, return as is
    if 'youtube.com/embed' in url:
        return url
    
    # Extract video ID from watch URL
    watch_match = re.search(r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]+)', url)
    if watch_match:
        video_id = watch_match.group(1)
        return f'https://www.youtube.com/embed/{video_id}'
    
    # If no match, return original URL
    return url

