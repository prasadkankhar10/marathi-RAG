import re
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory

class MarathiCleaner:
    def __init__(self):
        factory = IndicNormalizerFactory()
        self.normalizer = factory.get_normalizer("mr")

    def clean_text(self, text: str) -> str:
        if not text:
            return ""
        # Unicode normalization
        text = self.normalizer.normalize(text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

cleaner = MarathiCleaner()
