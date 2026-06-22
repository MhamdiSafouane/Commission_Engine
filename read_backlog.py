import fitz

doc = fitz.open(r'd:\commission_engine\commission_engine\requirements\backlog_topnet_en (1) (1) (1).pdf')
with open(r'd:\commission_engine\commission_engine\backlog_out.txt', 'w', encoding='utf-8') as f:
    for page in doc:
        f.write(page.get_text('text'))
        f.write('\n')
