import contextlib
import os.path
import pathlib

import mkdocs.config.config_options
import mkdocs.plugins
import mkdocs.structure.files

try:
    import properdocs.replacement_warning

    # Warn when this plugin is being used from the mkdocs executable.
    properdocs.replacement_warning.setup()
except ImportError:
    pass


class SameDirPlugin(mkdocs.plugins.BasePlugin):
    def __init__(self):
        # HACK: Before the code has a chance to kick in, remove the validation of directory paths,
        # so ProperDocs doesn't refuse to process docs alongside properdocs.yml.
        mkdocs.config.config_options.Dir.post_validation = _replace_validation
        with contextlib.suppress(AttributeError):
            mkdocs.config.config_options.DocsDir.post_validation = _replace_validation

    @classmethod
    def on_files(cls, files, config):
        result = []
        for f in files:
            # Exclude everything under site_dir.
            if f.src_dir and _is_path_under(base=config["site_dir"], path=f.abs_src_path):
                continue
            # Exclude non-document pages in the root of docs_dir.
            if (
                len(pathlib.Path(f.src_path).parts) > 1
                or f.is_documentation_page()
                or f.is_javascript()
                or f.is_css()
                or f.name == "CNAME"
                # Material's meta plugin reads this file in its own on_files hook.
                or (
                    f.src_path == ".meta.yml"
                    and hasattr(f, "inclusion")
                    and f.inclusion is mkdocs.structure.files.InclusionLevel.EXCLUDED
                )
            ):
                result.append(f)

        return mkdocs.structure.files.Files(result)


def _replace_validation(self, config, *args, **kwargs):
    # HACK: Also make so it doesn't realize we're using a subdirectory for the site dir and such.
    if "docs_dir" in config:
        config["docs_dir"] = os.path.join(config["docs_dir"], ".")


def _is_path_under(base, path):
    try:
        pathlib.Path(path).relative_to(base)
    except ValueError:
        return False
    else:
        return True
