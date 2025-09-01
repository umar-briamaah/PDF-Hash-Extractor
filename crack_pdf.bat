@echo off
echo ========================================
echo PDF Password Cracking Options
echo ========================================
echo.
echo 1. Try Hashcat with different modes
echo 2. Use John the Ripper (if available)
echo 3. Try online PDF password recovery
echo 4. Manual password attempts
echo.
echo Current hash files available:
dir *.txt
echo.
echo Hash content:
type hash.txt
echo.
echo ========================================
echo Ready to crack! Choose your method.
echo ========================================
pause
