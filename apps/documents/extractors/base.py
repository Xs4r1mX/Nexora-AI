from abc import ABC, abstractmethod


class BaseDocumentExtractor(ABC):

    @abstractmethod
    def extract(self, file_content: bytes) -> dict:
        pass