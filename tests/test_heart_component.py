from pathlib import Path
html = Path('heart_component/index.html').read_text(encoding='utf-8')
assert 'camera-controls' in html and 'auto-rotate' in html
assert 'touch-action="pan-y"' in html
assert 'sn_biocore_intro' in html and 'ATLA' in html
assert 'BPM ile senkron parlaklık vurgusu' in html
assert 'anatomik kasılma simülasyonu değildir' in html
assert 'DIŞ ANATOMİ' in html and 'İÇ KESİT' in html

print('3D kalp viewer / etkileşim / açılış ve fizyoloji uyarısı: OK')
