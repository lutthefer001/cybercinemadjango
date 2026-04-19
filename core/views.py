from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from .models import DownloadHistory
import yt_dlp
import json

def format_duration(seconds):
    if not seconds:
        return "N/A"
    try:
        seconds = int(seconds)
    except (ValueError, TypeError):
        return "N/A"
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{int(h)}:{int(m):02d}:{int(s):02d}"
    return f"{int(m)}:{int(s):02d}"

import random

def index(request):
    MOVIE_KEYWORDS = [
        "yangi jangari kino o'zbek tilida tarjima",
        "sarguzasht kino uzbek tilida",
        "fantastika kinolar uzbek",
        "hind kino uzbek tilida",
        "qiziqarli kinolar uzbek tilida",
        "Qasoskorlar o'zbek tilida",
        "Forsaj o'zbek tilida",
        "tarjima kinolar 2024",
        "tarjima kinolar 2025",
        "dahshatli kino uzbek tilida",
        "komediya kino uzbek tilida",
        "badiiy film tarjima",
        "O'rgimchak odam o'zbek tilida",
        "Jon Uik o'zbek tilida tarjima",
        "Matritsa kino o'zbek tilida",
        "Avatar kino o'zbek tilida"
    ]
    
    query = request.GET.get('q')
    
    if query:
        search_query = f"ytsearch12:{query} uzbek tilida kino"
    else:
        # Pick a random keyword to search for
        random_kwd = random.choice(MOVIE_KEYWORDS)
        search_query = f"ytsearch12:{random_kwd} to'liq kino"

    ydl_opts = {
        'format': 'best',
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'extract_flat': True,
    }

    results = []
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(search_query, download=False)
            entries = info_dict.get('entries', [])
            
            for entry in entries:
                results.append({
                    'id': entry.get('id'),
                    'title': entry.get('title'),
                    'thumbnail': entry.get('thumbnails', [{'url': ''}])[0].get('url') if entry.get('thumbnails') else '',
                    'duration': format_duration(entry.get('duration', 0)),
                    'url': entry.get('url')
                })
    except Exception as e:
        if not request.GET.get('ajax'):
            messages.error(request, f"Kinolarni yuklashda xatolik yuz berdi: {str(e)}")

    if not query:
        # Shuffle results slightly to make it even more random
        random.shuffle(results)
        
    if request.GET.get('ajax') == '1':
        return JsonResponse({'results': results})
    
    return render(request, 'index.html', {'results': results, 'query': query})

def watch(request):
    video_id = request.GET.get('v')
    if not video_id:
        return redirect('index')
        
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(url, download=False)
            
            title = info_dict.get('title', "Noma'lum kino")
            thumbnail = info_dict.get('thumbnail', '')
            duration = format_duration(info_dict.get('duration', 0))
            
            stream_url = info_dict.get('url')

            DownloadHistory.objects.create(
                title=title,
                original_url=url,
                thumbnail_url=thumbnail,
                duration=duration
            )

            context = {
                'title': title,
                'thumbnail': thumbnail,
                'duration': duration,
                'stream_url': stream_url,
                'original_url': url
            }
            return render(request, 'watch.html', context)
            
    except Exception as e:
        messages.error(request, f"Videoni yuklashda xatolik yuz berdi: {str(e)}")
        return redirect('index')
