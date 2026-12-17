import unittest
from html.parser import HTMLParser
from pathlib import Path

NOTES = Path(__file__).resolve().parents[1] / 'notes'
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}


class View(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack=[]
        self.rows=[]

    def handle_starttag(self, tag, attrs):
        node=(tag, dict(attrs))
        self.rows.append((tag, node[1], tuple(self.stack)))
        if tag not in VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                del self.stack[i:]
                return

    def page(self, slug):
        self.feed((NOTES / f'{slug}.html').read_text())
        return self

    def under(self, anchor, key, value=None):
        return [(t,a,path) for t,a,path in self.rows
                if any(p.get('id')==anchor for _,p in path)
                and key in a and (value is None or a[key]==value)]


class CoreDepthTests(unittest.TestCase):
    def test_every_prml_chapter_has_native_quick_visual_and_closed_source_layer(self):
        v=View().page('prml')
        for anchor in [f'ch{i}' for i in range(1,15)]:
            quick=v.under(anchor,'data-core-depth','easy')
            expert=v.under(anchor,'data-core-depth','detail')
            self.assertEqual(len(quick),1,anchor)
            self.assertEqual(len(expert),1,anchor)
            self.assertEqual(expert[0][0],'details',anchor)
            self.assertNotIn('open',expert[0][1],anchor)
            visuals=v.under(anchor,'data-core-visual')
            self.assertGreaterEqual(len(visuals),1,anchor)
            for _,a,path in visuals:
                self.assertFalse(any(t=='details' and x.get('data-core-depth')=='detail' for t,x in path),anchor+a['data-core-visual'])

    def test_priority_labs_and_supplemental_links_stay_visible_at_the_existing_anchors(self):
        v=View().page('prml')
        q=View().page('patchcore')
        for anchor,id_,view in [('ch12','pca-plane',v),('ch12','pca-lab',v),('score','patchcore-lab',q)]:
            actual=view.under(anchor,'id',id_)
            self.assertEqual(len(actual),1,id_)
            self.assertFalse(any(t=='details' for t,a in actual[0][2]),id_)
        for anchor,href in [('ch1','statistics.html#sampling'),('ch4','classical-models.html#features')]:
            self.assertEqual(len(v.under(anchor,'href',href)),1,anchor)
        self.assertEqual(len(q.under('score','data-core-visual','patchcore-c3')),1)
        for anchor in ('problem','pipeline','memory','score','limits'):
            self.assertEqual(len(q.under(anchor,'data-core-depth','easy')),1,anchor)
            self.assertEqual(len(q.under(anchor,'data-core-depth','detail')),1,anchor)
        paths=sorted(p.name for p in NOTES.glob('*.html') if 'assets/core-depth.css' in p.read_text())
        self.assertEqual(paths,['patchcore.html','prml.html'])

    def test_beginner_figures_expose_exact_illustrative_counts_as_data(self):
        q=View().page('patchcore')
        self.assertEqual([float(a['data-c3-distance']) for _,a,_ in q.under('score','data-c3-distance')],[5,3,1])
        v=View().page('prml')
        self.assertEqual([int(a['data-bayes-alert-count']) for _,a,_ in v.under('ch1','data-bayes-alert-count')],[18,49])
        self.assertEqual([a['data-frame-flags'] for _,a,_ in v.under('ch13','data-frame-flags')],['000111','010101'])


if __name__=='__main__':
    unittest.main()
