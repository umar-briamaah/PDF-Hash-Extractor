#!/usr/bin/env python3
"""
Simple PDF Hash Extractor
Extracts password hashes from PDF files for use with Hashcat.
"""

import os
import sys
import argparse
import re
from pathlib import Path

class Colors:
    """ANSI color codes for terminal output."""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

class PDFHashExtractor:
    """Extract password hashes from PDF files."""
    
    def __init__(self):
        self.colors = Colors()
        
    def print_banner(self):
        """Print the tool banner."""
        banner = f"""
{self.colors.CYAN}╔══════════════════════════════════════════════════════════════╗
║                {self.colors.BOLD}{self.colors.WHITE}PDF HASH EXTRACTOR{self.colors.END}{self.colors.CYAN}                ║
║                                                                  ║
║  {self.colors.WHITE}Extract password hashes from PDF files for Hashcat{self.colors.CYAN}        ║
║                                                                  ║
║  {self.colors.GREEN}🔓 Extract • 📝 Hash • 🚀 Ready for Hashcat{self.colors.CYAN}              ║
╚══════════════════════════════════════════════════════════════╝{self.colors.END}
"""
        print(banner)
    
    def print_success(self, message):
        """Print success message."""
        print(f"{self.colors.GREEN}✅ {message}{self.colors.END}")
    
    def print_error(self, message):
        """Print error message."""
        print(f"{self.colors.RED}❌ {message}{self.colors.END}")
    
    def print_warning(self, message):
        """Print warning message."""
        print(f"{self.colors.YELLOW}⚠️  {message}{self.colors.END}")
    
    def print_info(self, message):
        """Print info message."""
        print(f"{self.colors.BLUE}ℹ️  {message}{self.colors.END}")
    
    def print_progress(self, message):
        """Print progress message."""
        print(f"{self.colors.MAGENTA}🔄 {message}{self.colors.END}")
    
    def read_pdf_file(self, pdf_path):
        """Read PDF file and return its content."""
        try:
            with open(pdf_path, 'rb') as file:
                return file.read()
        except Exception as e:
            self.print_error(f"Failed to read PDF file: {e}")
            return None
    
    def _convert_to_hex(self, value):
        """Convert PDF string value to hex format."""
        try:
            # If it's already hex-encoded bytes, check if it's already hex
            if isinstance(value, bytes):
                # Check if the bytes represent a hex string
                try:
                    # Try to decode as hex string first
                    hex_str = value.decode('ascii')
                    # Validate it's actually hex
                    int(hex_str, 16)
                    return hex_str
                except (UnicodeDecodeError, ValueError):
                    # If not a hex string, convert bytes to hex
                    return value.hex()
            
            # If it's a string, it's likely already hex
            if isinstance(value, str):
                # Validate it's actually hex
                try:
                    int(value, 16)
                    return value
                except ValueError:
                    # If not hex, encode as bytes then convert to hex
                    return value.encode('latin-1').hex()
            
            return None
        except Exception as e:
            self.print_error(f"Error converting to hex: {e}")
            return None
    
    def extract_hash_pdf_14_16(self, pdf_content):
        """Extract hash from PDF 1.4-1.6 (MD5 + RC4)."""
        try:
            # Look for /O and /U entries in the PDF - handle multiple formats
            o_patterns = [
                rb'/O\s*\(([^)]+)\)',  # Parentheses format
                rb'/O\s*<([^>]+)>',    # Angle brackets format
                rb'/O\s*\[([^\]]+)\]', # Square brackets format
            ]
            
            u_patterns = [
                rb'/U\s*\(([^)]+)\)',  # Parentheses format
                rb'/U\s*<([^>]+)>',    # Angle brackets format
                rb'/U\s*\[([^\]]+)\]', # Square brackets format
            ]
            
            o_value = None
            u_value = None
            
            # Try to find O value
            for pattern in o_patterns:
                match = re.search(pattern, pdf_content)
                if match:
                    o_value = match.group(1)
                    break
            
            # Try to find U value
            for pattern in u_patterns:
                match = re.search(pattern, pdf_content)
                if match:
                    u_value = match.group(1)
                    break
            
            if o_value and u_value:
                # Handle different string formats
                o_hex = self._convert_to_hex(o_value)
                u_hex = self._convert_to_hex(u_value)
                
                if o_hex and u_hex:
                    # Determine hash length and format accordingly
                    if len(o_hex) == 64 and len(u_hex) == 64:
                        # 64-char hashes (SHA-256)
                        hash_string = f"$pdf$1*1*64*{o_hex}*{u_hex}"
                        return hash_string, "PDF 1.4-1.6 (SHA-256 + RC4)"
                    else:
                        # 40-char hashes (MD5)
                        hash_string = f"$pdf$1*1*40*{o_hex}*{u_hex}"
                        return hash_string, "PDF 1.4-1.6 (MD5 + RC4)"
            
            return None, None
            
        except Exception as e:
            self.print_error(f"Error extracting PDF 1.4-1.6 hash: {e}")
            return None, None
    
    def extract_hash_pdf_17(self, pdf_content):
        """Extract hash from PDF 1.7 (AES-256)."""
        try:
            # Look for /O and /U entries with AES encryption - handle multiple formats
            o_patterns = [
                rb'/O\s*\(([^)]+)\)',  # Parentheses format
                rb'/O\s*<([^>]+)>',    # Angle brackets format
                rb'/O\s*\[([^\]]+)\]', # Square brackets format
            ]
            
            u_patterns = [
                rb'/U\s*\(([^)]+)\)',  # Parentheses format
                rb'/U\s*<([^>]+)>',    # Angle brackets format
                rb'/U\s*\[([^\]]+)\]', # Square brackets format
            ]
            
            o_value = None
            u_value = None
            
            # Try to find O value
            for pattern in o_patterns:
                match = re.search(pattern, pdf_content)
                if match:
                    o_value = match.group(1)
                    break
            
            # Try to find U value
            for pattern in u_patterns:
                match = re.search(pattern, pdf_content)
                if match:
                    u_value = match.group(1)
                    break
            
            if o_value and u_value:
                # Handle different string formats
                o_hex = self._convert_to_hex(o_value)
                u_hex = self._convert_to_hex(u_value)
                
                if o_hex and u_hex:
                    # Determine hash length and format accordingly
                    if len(o_hex) == 64 and len(u_hex) == 64:
                        # 64-char hashes (SHA-256)
                        hash_string = f"$pdf$2*1*64*{o_hex}*{u_hex}"
                        return hash_string, "PDF 1.7 (SHA-256 + AES-256)"
                    else:
                        # 40-char hashes (MD5)
                        hash_string = f"$pdf$2*1*40*{o_hex}*{u_hex}"
                        return hash_string, "PDF 1.7 (MD5 + AES-256)"
            
            return None, None
            
        except Exception as e:
            self.print_error(f"Error extracting PDF 1.7 hash: {e}")
            return None, None
    
    def extract_hash_pdf_older(self, pdf_content):
        """Extract hash from older PDF versions (1.1-1.3)."""
        try:
            # Look for /O and /U entries - handle multiple formats
            o_patterns = [
                rb'/O\s*\(([^)]+)\)',  # Parentheses format
                rb'/O\s*<([^>]+)>',    # Angle brackets format
                rb'/O\s*\[([^\]]+)\]', # Square brackets format
            ]
            
            u_patterns = [
                rb'/U\s*\(([^)]+)\)',  # Parentheses format
                rb'/U\s*<([^>]+)>',    # Angle brackets format
                rb'/U\s*\[([^\]]+)\]', # Square brackets format
            ]
            
            o_value = None
            u_value = None
            
            # Try to find O value
            for pattern in o_patterns:
                match = re.search(pattern, pdf_content)
                if match:
                    o_value = match.group(1)
                    break
            
            # Try to find U value
            for pattern in u_patterns:
                match = re.search(pattern, pdf_content)
                if match:
                    u_value = match.group(1)
                    break
            
            if o_value and u_value:
                # Handle different string formats
                o_hex = self._convert_to_hex(o_value)
                u_hex = self._convert_to_hex(u_value)
                
                if o_hex and u_hex:
                    # Determine hash length and format accordingly
                    if len(o_hex) == 64 and len(u_hex) == 64:
                        # 64-char hashes (SHA-256)
                        hash_string = f"$pdf$0*1*64*{o_hex}*{u_hex}"
                        return hash_string, "PDF 1.1-1.3 (SHA-256 + RC4)"
                    else:
                        # 40-char hashes (MD5)
                        hash_string = f"$pdf$0*1*40*{o_hex}*{u_hex}"
                        return hash_string, "PDF 1.1-1.3 (MD5 + RC4)"
            
            return None, None
            
        except Exception as e:
            self.print_error(f"Error extracting older PDF hash: {e}")
            return None, None
    
    def extract_hash(self, pdf_path):
        """Extract hash from PDF file."""
        self.print_progress(f"Reading PDF file: {pdf_path}")
        
        pdf_content = self.read_pdf_file(pdf_path)
        if not pdf_content:
            return None, None
        
        self.print_progress("Analyzing PDF structure...")
        
        # Debug: Look for encryption-related patterns
        self._debug_pdf_structure(pdf_content)
        
        # Try different PDF versions in order of likelihood
        extraction_methods = [
            ("PDF 1.4-1.6 (MD5 + RC4)", self.extract_hash_pdf_14_16),
            ("PDF 1.7 (AES-256)", self.extract_hash_pdf_17),
            ("PDF 1.1-1.3 (Acrobat 2-4)", self.extract_hash_pdf_older),
        ]
        
        for pdf_type_name, extraction_method in extraction_methods:
            self.print_progress(f"Trying {pdf_type_name}...")
            hash_string, pdf_type = extraction_method(pdf_content)
            
            if hash_string:
                # Validate the hash
                is_valid, validation_msg = self._validate_hash(hash_string, pdf_type)
                if is_valid:
                    self.print_success(f"Hash validation passed: {validation_msg}")
                    return hash_string, pdf_type
                else:
                    self.print_warning(f"Hash validation failed: {validation_msg}")
                    # Continue trying other methods
        
        return None, None
    
    def _debug_pdf_structure(self, pdf_content):
        """Debug PDF structure to understand encryption parameters."""
        try:
            # Look for various encryption-related patterns
            patterns = [
                (rb'/O\s*\(([^)]+)\)', 'Owner password (O) - parentheses'),
                (rb'/O\s*<([^>]+)>', 'Owner password (O) - angle brackets'),
                (rb'/O\s*\[([^\]]+)\]', 'Owner password (O) - square brackets'),
                (rb'/U\s*\(([^)]+)\)', 'User password (U) - parentheses'),
                (rb'/U\s*<([^>]+)>', 'User password (U) - angle brackets'),
                (rb'/U\s*\[([^\]]+)\]', 'User password (U) - square brackets'),
                (rb'/P\s*(-?\d+)', 'Permissions (P)'),
                (rb'/V\s*(\d+)', 'Version (V)'),
                (rb'/R\s*(\d+)', 'Revision (R)'),
                (rb'/Length\s*(\d+)', 'Key length'),
                (rb'/Filter\s*/Standard', 'Standard filter'),
                (rb'/CF\s*<<', 'Crypt filter'),
                (rb'/Encrypt', 'Encrypt dictionary'),
                (rb'/ID\s*\[', 'Document ID'),
            ]
            
            found_patterns = []
            for pattern, description in patterns:
                matches = re.findall(pattern, pdf_content)
                if matches:
                    found_patterns.append(f"{description}: {matches[:2]}")  # Show first 2 matches
            
            if found_patterns:
                self.print_info("Found encryption parameters:")
                for pattern_info in found_patterns:
                    print(f"  {pattern_info}")
            else:
                self.print_warning("No encryption parameters found in PDF")
                
        except Exception as e:
            self.print_error(f"Error debugging PDF structure: {e}")
    
    def _validate_hash(self, hash_string, pdf_type):
        """Validate the extracted hash format."""
        try:
            if not hash_string:
                return False, "Hash string is empty"
            
            # Check basic format
            if not hash_string.startswith('$pdf$'):
                return False, "Hash doesn't start with $pdf$"
            
            # Split the hash
            parts = hash_string.split('*')
            if len(parts) != 5:
                return False, f"Hash has {len(parts)} parts, expected 5"
            
            # Check version
            version = parts[1]
            if version not in ['1', '2']:
                return False, f"Unknown PDF version: {version}"
            
            # Check O and U values are hex
            o_value = parts[3]
            u_value = parts[4]
            
            try:
                int(o_value, 16)
                int(u_value, 16)
            except ValueError:
                return False, "O or U values are not valid hex"
            
            # Check lengths (can be 40 chars for MD5 or 64 chars for SHA-256)
            if len(o_value) not in [40, 64] or len(u_value) not in [40, 64]:
                return False, f"O/U values should be 40 or 64 chars, got {len(o_value)}/{len(u_value)}"
            
            return True, "Hash format is valid"
            
        except Exception as e:
            return False, f"Validation error: {e}"
    
    def save_hash(self, hash_string, pdf_type, output_file):
        """Save hash to file."""
        try:
            with open(output_file, 'w') as f:
                f.write(f"# {pdf_type}\n")
                f.write(f"{hash_string}\n")
            
            self.print_success(f"Hash saved to: {output_file}")
            return True
            
        except Exception as e:
            self.print_error(f"Failed to save hash: {e}")
            return False
    
    def save_multiple_formats(self, hash_string, pdf_type, base_filename):
        """Save hash in multiple formats for different tools."""
        formats = {
            'hashcat': hash_string,
            'john': self._convert_to_john_format(hash_string),
            'clean': hash_string.split('*')[0] + '*' + hash_string.split('*')[1] + '*' + hash_string.split('*')[2] + '*' + hash_string.split('*')[3] + '*' + hash_string.split('*')[4]
        }
        
        saved_files = []
        for format_name, format_hash in formats.items():
            filename = f"{base_filename}_{format_name}.txt"
            try:
                with open(filename, 'w') as f:
                    f.write(f"# {pdf_type} - {format_name.upper()} format\n")
                    f.write(f"{format_hash}\n")
                saved_files.append(filename)
                self.print_success(f"Hash saved in {format_name} format: {filename}")
            except Exception as e:
                self.print_error(f"Failed to save {format_name} format: {e}")
        
        return saved_files
    
    def _convert_to_john_format(self, hashcat_hash):
        """Convert Hashcat format to John the Ripper format."""
        try:
            # Hashcat format: $pdf$1*1*40*o_hash*u_hash
            # John format: $pdf$1*1*40*o_hash*u_hash (usually the same)
            return hashcat_hash
        except Exception as e:
            self.print_error(f"Error converting to John format: {e}")
            return hashcat_hash
    
    def print_hashcat_commands(self, hash_string, pdf_type):
        """Print Hashcat commands for the extracted hash."""
        print(f"\n{self.colors.CYAN}╔══════════════════════════════════════════════════════════════╗")
        print(f"║                {self.colors.BOLD}{self.colors.WHITE}HASHCAT COMMANDS{self.colors.END}{self.colors.CYAN}                ║")
        print(f"╚══════════════════════════════════════════════════════════════╝{self.colors.END}")
        
        if "1.4-1.6" in pdf_type:
            mode = "10500"
        elif "1.7" in pdf_type:
            mode = "10501"
        else:
            mode = "10500"  # Default
        
        print(f"\n{self.colors.WHITE}Hashcat Mode: {self.colors.YELLOW}{mode}{self.colors.END}")
        print(f"{self.colors.WHITE}PDF Type: {self.colors.YELLOW}{pdf_type}{self.colors.END}")
        
        print(f"\n{self.colors.GREEN}Dictionary Attack:{self.colors.END}")
        print(f"{self.colors.CYAN}hashcat -m {mode} -a 0 hash.txt wordlist.txt{self.colors.END}")
        
        print(f"\n{self.colors.GREEN}Brute Force Attack:{self.colors.END}")
        print(f"{self.colors.CYAN}hashcat -m {mode} -a 3 hash.txt ?a?a?a?a?a?a?a?a{self.colors.END}")
        
        print(f"\n{self.colors.GREEN}Mask Attack (8 digits):{self.colors.END}")
        print(f"{self.colors.CYAN}hashcat -m {mode} -a 3 hash.txt ?d?d?d?d?d?d?d?d{self.colors.END}")
        
        print(f"\n{self.colors.GREEN}Hybrid Attack (wordlist + mask):{self.colors.END}")
        print(f"{self.colors.CYAN}hashcat -m {mode} -a 6 hash.txt wordlist.txt ?d?d?d?d{self.colors.END}")
        
        print(f"\n{self.colors.YELLOW}Note: Replace 'hash.txt' with your hash file and 'wordlist.txt' with your wordlist{self.colors.END}")
    
    def run(self, pdf_path, output_file=None):
        """Run the hash extraction process."""
        self.print_banner()
        
        # Check if PDF file exists
        if not os.path.exists(pdf_path):
            self.print_error(f"PDF file not found: {pdf_path}")
            return False
        
        # Extract hash
        hash_string, pdf_type = self.extract_hash(pdf_path)
        
        if not hash_string:
            self.print_error("Failed to extract hash from PDF")
            self.print_info("Make sure the PDF is password-protected")
            return False
        
        self.print_success(f"Hash extracted successfully!")
        self.print_info(f"PDF Type: {pdf_type}")
        
        # Display hash
        print(f"\n{self.colors.CYAN}Extracted Hash:{self.colors.END}")
        print(f"{self.colors.WHITE}{hash_string}{self.colors.END}")
        
        # Save hash if output file specified
        if output_file:
            if self.save_hash(hash_string, pdf_type, output_file):
                self.print_info(f"Hash saved to: {output_file}")
            
            # Also save in multiple formats
            base_name = output_file.replace('.txt', '')
            saved_files = self.save_multiple_formats(hash_string, pdf_type, base_name)
            if saved_files:
                self.print_info(f"Additional formats saved: {', '.join(saved_files)}")
        
        # Print Hashcat commands
        self.print_hashcat_commands(hash_string, pdf_type)
        
        return True

def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Extract password hashes from PDF files for Hashcat",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pdf_hash_extractor.py document.pdf
  python pdf_hash_extractor.py document.pdf -o hash.txt
  python pdf_hash_extractor.py document.pdf --output extracted_hash.txt
        """
    )
    
    parser.add_argument('pdf_file', help='Path to the password-protected PDF file')
    parser.add_argument('-o', '--output', help='Output file to save the hash')
    
    args = parser.parse_args()
    
    # Create extractor instance
    extractor = PDFHashExtractor()
    
    # Run extraction
    success = extractor.run(args.pdf_file, args.output)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
