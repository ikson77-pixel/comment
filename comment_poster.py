#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
오늘의PPC 댓글 전송기 + AI 댓글 자동 생성

사용법:
  python comment_poster.py                    # 설정된 댓글 전송
  python comment_poster.py --post 532624      # 특정 게시글 번호로 AI 댓글 생성 후 전송
  python comment_poster.py --posts 532624 532630  # 여러 게시글 번호로 AI 댓글 생성 후 전송
  python comment_poster.py --list             # 오늘의PPC 최근 글 목록 보기
"""

import urllib.request
import urllib.parse
import time
import sys
import re
import os
import argparse

# ===== 설정 =====
BOT_URL = "http://mobile.todaysppc.com/renewal/bot_comment.php"
LIST_URL = "http://mobile.todaysppc.com/renewal/list.php?id=free"
PASSWORD = "1234"
DEFAULT_DELAY = 2  # секунда между запросами

# ===== 게시글 내용 가져오기 =====
def get_post_content(post_no):
    """게시글 내용을 가져옴"""
    try:
        url = f"{LIST_URL.replace('list.php', 'view.php')}&no={post_no}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read()
            # EUC-KR로 인코딩된 HTML 디코딩
            try:
                html = html.decode('euc-kr')
            except:
                html = html.decode('utf-8', errors='replace')
        
        # 내용 추출
        match = re.search(r'<div id="content-view">(.*?)</div>', html, re.DOTALL)
        if match:
            content = re.sub(r'<br\s*/?>', ' | ', match.group(1))
            content = re.sub(r'<[^>]+>', '', content)
            content = re.sub(r'\s+', ' ', content).strip()
            # login 체크
            if 'login' in content.lower() or len(content) < 10:
                return None, "로그인 필요"
            return content[:800], None
        
        # 제목 추출
        match = re.search(r'<li data-role="list-divider">(.*?)</li>', html)
        if match:
            return f"[제목: {match.group(1)}] (내용 확인 불가)", None
        
        return None, "내용 없음"
        
    except Exception as e:
        return None, str(e)

# ===== AI 댓글 생성 =====
def generate_comment(post_content):
    """게시글 내용에 맞는 공감가는 댓글을 생성"""
    # 간단한 키워드 기반 댓글 생성
    # 실제로는 AI API를 호출하면 더 좋음
    
    keywords = {
        'money': ['돈', '적금', '투자', '수익', '통장'],
        'food': ['먹', '밥', '음식', '바베큐', '고기', '치킨', '맥주'],
        'tech': ['폰', '폰트', '아이폰', '갤럭시', 'LG', '삼성', '애플', '기기'],
        'life': ['여름', '더위', '습', '에어컨', '계절'],
        'sports': ['야구', '축구', '라이브', '경기', '삼성', 'LG', '벼'],
        'car': ['차', '벤츠', '자동차', '운전'],
        'happy': ['기분', '좋', '행복', '즐거'],
        'sad': ['슬프', '힘들', '우울', '막막'],
        'question': ['?', '어떻게', '왜', '뭘까', '궁금'],
    }
    
    comments = []
    content_lower = post_content.lower()
    
    # 키워드 매칭
    if any(w in content_lower for w in keywords['food']):
        comments.append("맛있어 보여요!писання羡慕眼光眼羡")
    if any(w in content_lower for w in keywords['tech']):
        comments.append("기기 이야기면 항상궁금하네요 최신 가전은 눈길도occhio")
    if any(w in content_lower for w in keywords['summer']):
        comments.append("여름철对策이 필요하죠 더위에 지치신다니健康관리도 중요합니다")
    if any(w in content_lower for w in keywords['sports']):
        comments.append("스포츠 이야기면 분위기가 활기차네요!)
    if any(w in content_lower for w in keywords['money']):
        comments.append("경제 이야기는 항상的现实적이죠 공감합니다")
    if any(w in content_lower for w in keywords['car']):
        comments.append("자동차 이야기면driver로서 共感되는 점이 많네요")
    if any(w in content_lower for w in keywords['sad']):
        comments.append("힘내시는 말씀 드리고 싶네요 이겨내실 거예요")
    if any(w in content_lower for w in keywords['happy']):
        comments.append("기분 좋은 소식이네요 나눠주셔서 감사합니다")
    
    # 기본 댓글
    if not comments:
        comments.append("글 읽었습니다 좋은 하루 되세요")
    
    # 랜덤하게 선택 (실제로는 AI API 사용 권장)
    import random
    return random.choice(comments)

# ===== 댓글 전송 =====
def post_comment(post_no, comment):
    """댓글 전송 (EUC-KR 인코딩)"""
    try:
        euckr = comment.encode('euc-kr')
        body = f"password={PASSWORD}&post_no={post_no}&comment=" + urllib.parse.quote(euckr, safe="")
        body = body.encode('euc-kr')
        
        req = urllib.request.Request(
            BOT_URL,
            data=body,
            headers={'Content-Type': 'application/x-www-form-urlencoded; charset=euc-kr'}
        )
        
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = resp.read().decode('utf-8', errors='replace')
            
            if 'ok' in result:
                print(f"✅ [{post_no}] 완료: {comment}")
                return True
            else:
                print(f"❌ [{post_no}] 실패")
                return False
                
    except Exception as e:
        print(f"❌ [{post_no}] 오류: {e}")
        return False

# ===== 최근 글 목록 =====
def get_recent_posts(count=15):
    """최근 게시글 목록 가져오기"""
    try:
        req = urllib.request.Request(LIST_URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read()
            try:
                html = html.decode('euc-kr')
            except:
                html = html.decode('utf-8', errors='replace')
        
        # 게시글 추출
        posts = []
        items = re.split(r'<li>\s*(?:<!--.*?-->)?\s*<a href', html)
        
        for item in items[1:count+1]:
            no_match = re.search(r'no=(\d+)', item)
            title_match = re.search(r'<strong>(.*?)</strong>', item)
            date_match = re.search(r'(\d{2}-\d{2} \d{2}:\d{2})', item)
            hit_match = re.search(r'Hit:(\d+)', item)
            comment_match = re.search(r'ui-li-count">(\d+)</span>', item)
            
            if no_match and title_match:
                title = title_match.group(1)
                title = re.sub(r'<i[^>]+></i>', '', title)
                title = title.replace('&nbsp;', ' ').replace('&#9330;', '📌').strip()
                
                posts.append({
                    'no': no_match.group(1),
                    'title': title,
                    'date': date_match.group(1) if date_match else '',
                    'hit': hit_match.group(1) if hit_match else '',
                    'comments': comment_match.group(1) if comment_match else '0'
                })
        
        return posts
        
    except Exception as e:
        print(f"목록 가져오기 실패: {e}")
        return []

# ===== 메인 =====
def main():
    parser = argparse.ArgumentParser(description='오늘의PPC 댓글 전송기')
    parser.add_argument('--post', type=str, help='단일 게시글 번호')
    parser.add_argument('--posts', type=str, nargs='+', help='여러 게시글 번호')
    parser.add_argument('--list', action='store_true', help='최근 글 목록 보기')
    parser.add_argument('--count', type=int, default=15, help='목록 개수 (기본: 15)')
    parser.add_argument('--no-delay', action='store_true', help='딜레이 없이 바로 전송')
    
    args = parser.parse_args()
    
    # 최근 목록 보기
    if args.list:
        print("=" * 70)
        print("오늘의PPC 자유게시판 - 최근 글 목록")
        print("=" * 70)
        posts = get_recent_posts(args.count)
        for p in posts:
            print(f"[{p['no']}] {p['title']}")
            print(f"     📅 {p['date']} | 👁️ {p['hit']}Hit | 💬 {p['comments']}개")
        print("=" * 70)
        print(f"총 {len(posts)}개 글")
        print("\n사용법: python comment_poster.py --post 532624")
        return
    
    # 특정 게시글 처리
    post_nos = []
    
    if args.post:
        post_nos = [args.post]
    elif args.posts:
        post_nos = args.posts
    else:
        # 수동 댓글 목록
        print("=" * 60)
        print("오늘의PPC 댓글 전송기 (수동 모드)")
        print("=" * 60)
        print("AI 댓글 생성은 --post 또는 --posts 옵션을 사용하세요.")
        print("예: python comment_poster.py --post 532624")
        return
    
    print("=" * 60)
    print("오늘의PPC 댓글 전송기 (AI 생성 모드)")
    print("=" * 60)
    print(f"처리할 게시글: {len(post_nos)}개\n")
    
    delay = 0 if args.no_delay else DEFAULT_DELAY
    
    for i, post_no in enumerate(post_nos, 1):
        print(f"[{i}/{len(post_nos)}] 게시글 {post_no} 처리 중...")
        
        # 내용 가져오기
        content, error = get_post_content(post_no)
        if error:
            print(f"   ❌ 내용 가져오기 실패: {error}")
            if delay > 0 and i < len(post_nos):
                time.sleep(delay)
            continue
        
        print(f"   📄 내용: {content[:100]}...")
        
        # AI 댓글 생성
        comment = generate_comment(content)
        print(f"   💬 AI 댓글: {comment}")
        
        # 전송
        post_comment(post_no, comment)
        
        if delay > 0 and i < len(post_nos):
            print(f"   ⏱️ {delay}초 대기...")
            time.sleep(delay)
    
    print(f"\n✅ 완료! ({len(post_nos)}개)")

if __name__ == "__main__":
    main()
