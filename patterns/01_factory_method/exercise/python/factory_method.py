from abc import ABC, abstractmethod

#* Product

class ReportFormatter(ABC):
    @abstractmethod
    def format(self, title:str, body:str) -> str:
        raise NotImplementedError
    
class MarkdownFormatter(ReportFormatter):
    def format(self, title:str, body:str) -> str:
        if not title.strip():
            raise ValueError("Title cannot be empty or contain only whitespace.")

        return f"# {title}\n\n{body}"

class HtmlFormatter(ReportFormatter):
    def format(self, title:str, body:str) -> str:
        if not title.strip():
            raise ValueError("Title cannot be empty or contain only whitespace.")
        
        return f"<h1>{title}</h1><p>{body}</p>"
    
#* Factory

class ReportExporter(ABC):
    @abstractmethod
    def create_formatter(self) -> ReportFormatter:
        raise NotImplementedError
    
    def export_report(self, title:str, body:str) -> str:
        formatter = self.create_formatter()
        
        #* Workflow
        output = f"BEGIN REPORT\n"
        output = output + formatter.format(title, body)
        output = output + "\nEND REPORT"
        return output

class MarkdownExporter(ReportExporter):
    def create_formatter(self) -> ReportFormatter:
        return MarkdownFormatter()
    
class HtmlExporter(ReportExporter):
    def create_formatter(self) -> ReportFormatter:
        return HtmlFormatter()


def main():
    export = MarkdownExporter()
    export.export_report()