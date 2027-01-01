"""Where the pipeline's files are."""

from pathlib import Path

_PIPELINE = Path(__file__).resolve().parent

# The subpopulation definitions. The site and the pipeline read the same file.
LIBRARY = _PIPELINE.parent / "web" / "lib" / "library.json"

# Which survey fields and tract tables are used, and the groups of job codes.
CONFIG = _PIPELINE / "config"

# Downloads from the Census Bureau, and tables made directly from them.
CENSUS_CACHE = _PIPELINE / "cache" / "census"

# One scored result per definition, response_<hash>.json, about 350 KB each.
# The name depends only on the definition: delete the folder after changing the
# data, the code or a file in config/.
SUBPOPULATION_CACHE = _PIPELINE / "cache" / "subpopulations"
