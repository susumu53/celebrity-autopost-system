from datetime import datetime

def get_article_styles():
    """デザイン用の共通CSSを取得"""
    return """
<style>
  .p-article { font-family: 'Helvetica Neue', Arial, 'Hiragino Kaku Gothic ProN', 'Hiragino Sans', Meiryo, sans-serif; line-height: 1.5; color: #333; max-width: 800px; margin: 0 auto; background: #fff; }
  .p-header { background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%); color: #fff; padding: 20px; border-radius: 10px; margin-bottom: 20px; display: flex; gap: 15px; align-items: center; box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
  .p-header-img { width: 100px; height: 100px; border-radius: 50%; object-fit: cover; border: 3px solid #00d2ff; flex-shrink: 0; background: #333; }
  .p-header-info h1 { font-size: 1.4em; margin: 0 0 4px; font-weight: 800; }
  .p-header-info .p-badge { display: inline-block; background: #00d2ff; color: #000; padding: 1px 10px; border-radius: 20px; font-size: 0.7em; font-weight: 700; margin-bottom: 4px; }
  .p-section { margin-bottom: 20px; padding: 0 5px; }
  .p-section-title { font-size: 1.15em; font-weight: 700; color: #1a1a2e; border-bottom: 3px solid #00d2ff; padding-bottom: 4px; margin-bottom: 12px; display: flex; align-items: center; gap: 8px; }
  
  .p-profile-table { width: 100%; border-collapse: collapse; margin-bottom: 10px; border-radius: 6px; overflow: hidden; border: 1px solid #ebeef5; }
  .p-profile-table th { background: #f4f7f9; color: #2c5364; padding: 8px 10px; text-align: left; width: 30%; font-weight: 600; border: 1px solid #ebeef5; }
  .p-profile-table td { padding: 8px 10px; background: #fff; border: 1px solid #ebeef5; }
  
  .p-news-card { background: #fff; border: 1px solid #eee; border-radius: 10px; padding: 15px; margin-bottom: 12px; }
  .p-news-title { font-size: 1.05em; font-weight: 700; margin-bottom: 5px; }
  .p-news-title a { color: #2c5364; text-decoration: none; }
  .p-news-excerpt { font-size: 0.88em; color: #666; margin: 8px 0; }
  .p-news-meta { font-size: 0.75em; color: #999; display: flex; gap: 12px; }

  .p-comp-wrapper { overflow-x: auto; margin: 10px 0; border-radius: 6px; border: 1px solid #eee; }
  .p-comp-table { width: 100%; border-collapse: collapse; min-width: 450px; font-size: 0.85em; }
  .p-comp-table th { background: #2c5364; color: #fff; padding: 8px; text-align: center; }
  .p-comp-table td { padding: 8px; border: 1px solid #eee; text-align: center; }
  .p-price { color: #e94560; font-weight: 700; }
  .p-star { color: #f1c40f; letter-spacing: 1px; }

  .p-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 12px; }
  .p-card { border-radius: 8px; overflow: hidden; border: 1px solid #eee; background: #fff; }
  .p-card img { width: 100%; aspect-ratio: 1/1; object-fit: cover; background: #f8f9fa; }
  .p-card-body { padding: 8px; text-align: center; }
  .p-card-title { font-size: 0.75em; height: 3em; overflow: hidden; margin-bottom: 5px; font-weight: 600; line-height: 1.4; }
  .p-btn-link { background: #00d2ff; color: #fff; padding: 4px 8px; border-radius: 4px; text-decoration: none; font-weight: 600; font-size: 0.75em; display: inline-block; }
  
  .p-footer { text-align: center; padding: 30px 20px; color: #aaa; font-size: 0.75em; border-top: 1px solid #eee; }
  @media (max-width: 600px) { .p-header { padding: 15px; } .p-grid { grid-template-columns: repeat(2, 1fr); } }
</style>
"""

def build_article_html(celebrity_name, wiki_profile, news_list, dmm_products, youtube_video_id=None, include_styles=True):
    """
    芸能人記事の HTML を組み立てる。
    """
    today = datetime.now().strftime("%Y年%m月%d日")
    css = get_article_styles() if include_styles else ""
    
    # ヘッダー
    thumbnail = wiki_profile.get("thumbnail_url") if wiki_profile else ""
    photo_html = f'<img src="{thumbnail}" class="p-header-img" alt="{celebrity_name}">' if thumbnail else '<div class="p-header-img" style="display:flex;align-items:center;justify-content:center;font-size:30px;background:#eee;color:#999;">👤</div>'
    
    header_html = f"""
<div class="p-header">
  {photo_html}
  <div class="p-header-info">
    <div class="p-badge">TOPICS</div>
    <h1>{celebrity_name}</h1>
    <div style="font-size:0.8em; opacity:0.8;">{today} 更新</div>
  </div>
</div>
"""

    # プロフィール
    profile_html = ""
    if wiki_profile and wiki_profile.get("summary"):
        rows = ""
        items = [("生年月日", "birth_date"), ("出身地", "hometown"), ("血液型", "blood_type"), ("身長", "height"), ("職業", "occupation")]
        for label, key in items:
            val = wiki_profile.get(key)
            if val and val != "不明":
                rows += f"<tr><th>{label}</th><td>{val}</td></tr>"
        
        profile_table = f'<table class="p-profile-table">{rows}</table>' if rows else ""
        profile_html = f"""
<div class="p-section">
  <div class="p-section-title">✨ プロフィール</div>
  {profile_table}
  <div style="font-size:0.88em; color:#444; margin-bottom:8px;">{wiki_profile.get('summary', '')}</div>
  <a href="{wiki_profile.get('wiki_url', '#')}" target="_blank" style="color:#00d2ff; font-size:0.75em; text-decoration:none;">Wikipediaでもっと見る →</a>
</div>
"""

    # ニュース
    news_html = ""
    if news_list:
        items = ""
        for n in news_list[:3]:
            items += f"""
<div class="p-news-card">
  <div class="p-news-title"><a href="{n['link']}" target="_blank">{n['title']}</a></div>
  <div class="p-news-excerpt">{n.get('excerpt', '')}</div>
  <div class="p-news-meta">
    <span>📍 {n.get('source', 'ニュース')}</span>
    <span>⏰ {n.get('published', '')}</span>
  </div>
</div>
"""
        news_html = f"""
<div class="p-section">
  <div class="p-section-title">📰 最新ニュース</div>
  {items}
</div>
"""

    # DMM 比較表 & 商品 (有効な商品のみ表示)
    dmm_html = ""
    valid_products = [p for p in dmm_products if p.get('title')]
    if valid_products:
        # 比較表
        comp_rows = ""
        for p in valid_products[:5]:
            stars = "★" * int(float(p.get('review_average', 0))) if p.get('review_average') and float(p.get('review_average')) > 0 else "ー"
            comp_rows += f"""
<tr>
  <td style="text-align:left; font-weight:600;">{p['title'][:20]}...</td>
  <td class="p-star">{stars}</td>
  <td class="p-price">{p.get('price') or 'ー'}</td>
  <td><a href="{p['affiliate_url']}" class="p-btn-link" target="_blank">詳細</a></td>
</tr>"""
        
        # グリッド
        grid_items = ""
        for p in valid_products[:6]:
            img = p.get('image_url') or "https://p.dmm.com/p/general/base/noimage_large.png"
            grid_items += f"""
<div class="p-card">
  <img src="{img}" alt="">
  <div class="p-card-body">
    <div class="p-card-title">{p['title']}</div>
    <div class="p-price" style="font-size:0.8em; margin-bottom:5px;">{p.get('price', '')}</div>
    <a href="{p['affiliate_url']}" class="p-btn-link" target="_blank">DMMで見る</a>
  </div>
</div>
"""

        dmm_html = f'<div class="p-section">'
        if comp_rows:
            dmm_html += f'<div class="p-section-title">🛒 人気アイテム比較</div><div class="p-comp-wrapper"><table class="p-comp-table"><thead><tr><th>作品名</th><th>評価</th><th>価格</th><th>詳細</th></tr></thead><tbody>{comp_rows}</tbody></table></div>'
        dmm_html += f'<div class="p-section-title">📸 注目ラインナップ</div><div class="p-grid">{grid_items}</div></div>'

    footer_html = f"""
<div class="p-footer">
  情報提供: Wikipedia / DMM.com / Google News<br>
  © {datetime.now().year} 芸能ニュース特報便
</div>
""" if include_styles else ""

    return f'<div class="p-article">{css}{header_html}{profile_html}{news_html}{dmm_html}{footer_html}</div>'

def build_article_title(name, news_list):
    return f"【最新】{name}のプロフィールと出演作品・ニュースまとめ｜{datetime.now().strftime('%Y年%m月%d日')}"
