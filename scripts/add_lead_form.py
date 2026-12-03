#!/usr/bin/env python3
"""Insert the LeadSmart lead form on every page.

- The vendor's loader script goes in <head>.
- The form iframe goes in its own section at the end of <main>, just above the footer.

Both blocks sit between marker comments, so re-running replaces them in place
(no duplicates), and `--remove` takes them out again.
The vendor code is unchanged except the iframe gets max-width:100% so its fixed
600px width cannot cause horizontal scrolling on phones.
"""
import glob, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEAD = '''<!-- leadsmart-head:start -->
<script type="text/javascript">
var po_host=(("https:"==document.location.protocol)?"https://":"http://");
document.write(unescape("%3Cscript src='"+po_host+"leads.leadsmartinc.com/js/embed/embed.js?apikey=eb7353a561f876a7c03543787a0cd05ac8a926d3&affiliate_source=2janisnamore1&buttons=btn-success' type='text/javascript'%3E%3C/script%3E"));
</script>
<!-- leadsmart-head:end -->
'''

FORM = '''<!-- leadsmart-form:start -->
<section class="sec" id="request-service"><div class="wrap" style="text-align:center">
<p class="eyebrow">Request a plumber online</p>
<iframe src="//leads.leadsmartinc.com/?api_key=eb7353a561f876a7c03543787a0cd05ac8a926d3&affiliate_source=2janisnamore1&funnel=4&category=1&step=1&buttons=btn-success" width="600" height="545" frameborder="0" title="Request a plumber online form" style="max-width:100%;border:0"></iframe>
</div></section>
<!-- leadsmart-form:end -->
'''

BLOCK = re.compile(r'<!-- leadsmart-(head|form):start -->.*?<!-- leadsmart-\1:end -->\n?', re.S)


def process(path, remove=False):
    s = io.open(path, encoding='utf-8').read()
    s2 = BLOCK.sub('', s)
    if not remove:
        assert s2.count('</head>') == 1 and s2.count('</main>') == 1, path
        s2 = s2.replace('</head>', HEAD + '</head>', 1)
        s2 = s2.replace('</main>', FORM + '</main>', 1)
    if s2 != s:
        io.open(path, 'w', encoding='utf-8', newline='\n').write(s2)
        return True
    return False


if __name__ == '__main__':
    remove = '--remove' in sys.argv
    pages = [p for p in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True)
             if not os.path.relpath(p, ROOT).startswith(('.git', 'scripts', 'queue'))]
    changed = sum(process(p, remove) for p in pages)
    print(f'{"removed from" if remove else "lead form on"} {len(pages)} pages ({changed} files changed)')
