
from apps.documents.services.text_chunking_service import TextChunker


extracted_text = """
Acme Cloud Systems: Employee Remote Work & Security Policy
 
 Document ID: POL-HR-2026-09 | Effective Date: October 1, 2026 | Owner: People & InfoSec
 
 1. Remote Work Eligibility & Stipend
 
 Full-time employees who have completed their 90-day probationary period are eligible for hybrid or fully remote work arrangements with manager approval. Approved remote employees receive a one-time home office setup stipend of $750 (or ₹60,000 for India-based staff) to purchase ergonomic furniture or monitors. Additionally, Acme provides a monthly internet and co-working allowance of $100 (or ₹8,000), expensed via the internal portal by the 25th of each month.
 
 2. Hardware & Device Security Requirements
 
 All company work must be performed exclusively on Acme-issued laptops encrypted with FileVault (macOS) or BitLocker (Windows). Employees must adhere to the following security controls:
 
 Hardware Security Keys: YubiKey FIDO2 authentication is mandatory for accessing production AWS environments, GitHub repositories, and the VPN.
 
 Public Wi-Fi Policy: Connecting to public Wi-Fi networks in cafes, airports, or hotels is strictly prohibited unless routed through the Acme WireGuard VPN.
 
 Screen Lock Timeout: Automatic screen lock must be configured to activate after no more than 5 minutes of inactivity.
 
 Lost or Stolen Devices: Must be reported to the InfoSec Incident Hotline (+1-800-555-0199) within 2 hours of discovery so remote wipe can be initiated.
 
 3. Working Hours & Core Overlap
 
 While Acme supports asynchronous workflows, all team members must maintain a 4-hour daily core overlap window with their primary squad. For squads spanning India (IST) and Europe (CET), the mandatory overlap window is 1:30 PM to 5:30 PM IST (9:00 AM to 1:00 PM CET).
 """


chunker = TextChunker(
    chunk_size=500,
    chunk_overlap=100,
)

chunks = chunker.chunk(extracted_text)

for chunk in chunks:
    print(chunk["index"])
    print(chunk["token_count"])
    print(chunk["text"])