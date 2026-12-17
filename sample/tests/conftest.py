from tldextract import tldextract

# Use the packaged suffix list during fixture collection.
tldextract.TLD_EXTRACTOR = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)
