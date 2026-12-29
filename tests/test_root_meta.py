import unittest

from mkdocs.structure import files

from mkdocs_same_dir.plugin import SameDirPlugin


@unittest.skipUnless(hasattr(files, "InclusionLevel"), "Requires MkDocs file exclusions")
class RootMetaTest(unittest.TestCase):
    def test_excluded_meta_is_available_to_later_plugins(self):
        meta = files.File(".meta.yml", "docs", "site", True)
        meta.inclusion = files.InclusionLevel.EXCLUDED
        config_file = files.File("mkdocs.yml", "docs", "site", True)

        result = SameDirPlugin.on_files(files.Files([meta, config_file]), {"site_dir": "site"})

        self.assertEqual(list(result), [meta])
        self.assertEqual(meta.inclusion, files.InclusionLevel.EXCLUDED)
