import importlib.util
from pathlib import Path
import unittest
import tempfile
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
parse=module('parse','src/parsing/parse.py')
chunk=module('chunk','src/chunking/chunk_embed.py')
class PipelineTests(unittest.TestCase):
    def test_clean_accents_hyphen(self):
        self.assertEqual(parse.clean('e\u0301motion\u00a0  impor-\ntante'),'émotion importante')
    def test_number_is_information(self):
        self.assertIn('1997',parse.clean('Publication\n1997\nRéférence'))
    def test_chunk_coverage(self):
        text=('La reconnaissance des émotions nécessite du contexte. '*50).strip()
        spans=list(chunk.chunk_spans(text))
        covered=set()
        for a,b in spans:
            self.assertLessEqual(b-a,500);covered.update(range(a,b))
        self.assertTrue(all(i in covered for i,c in enumerate(text) if not c.isspace()))
        self.assertTrue(all(spans[i+1][0] < spans[i][1] for i in range(len(spans)-1)))
    def test_html_primary_content(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'page.html'
            p.write_text('<html><body><article>encart annexe</article><div class=entry-content>émotion pertinente</div><nav>menu</nav></body></html>')
            units,_=parse.read_units(p)
            self.assertEqual(units[0]['raw_text'],'émotion pertinente')
    def test_docx_tables(self):
        from docx import Document
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'table.docx';d=Document();d.add_paragraph('Contexte');t=d.add_table(rows=1,cols=2);t.cell(0,0).text='Émotion';t.cell(0,1).text='Joie';d.save(p)
            units,_=parse.read_units(p)
            self.assertIn('Émotion | Joie',units[0]['raw_text'])
    def test_invalid_overlap(self):
        for size,overlap in [(500,500),(500,-1),(0,0)]:
            with self.assertRaises(ValueError):list(chunk.chunk_spans('texte',size,overlap))
    def test_exact_offsets(self):
        text='a'*2000
        self.assertEqual(chunk.chunk_text(text),[text[a:b] for a,b in chunk.chunk_spans(text)])
if __name__=='__main__':unittest.main()
