import unittest
from audit import audit
class TestAudit(unittest.TestCase):
    def result(self,html,key):return next(r for r in audit(html) if r["check"]==key)
    def test_title(self):self.assertEqual(self.result("<title>Example</title>","Document title")["status"],"pass")
    def test_image_alt(self):self.assertEqual(self.result('<img src="a.png">',"Image alt attributes")["status"],"review")
    def test_form_label(self):self.assertEqual(self.result('<label for="x">Name</label><input id="x">',"Explicit form labels")["status"],"pass")
    def test_duplicate(self):self.assertEqual(self.result('<p id="a">One</p><p id="a">Two</p>',"Unique IDs")["status"],"review")
    def test_script(self):self.assertEqual(self.result('<script src="main.js" defer></script>',"Non-blocking external scripts")["status"],"pass")
if __name__=="__main__":unittest.main()
