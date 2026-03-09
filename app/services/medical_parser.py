"""Medical entity extraction from OCR text."""
import re
from typing import List, Dict, Any, Optional
from app.utils.logging import get_logger
from app.services.medicine_database import medicine_db

logger = get_logger(__name__)


class MedicalParser:
    """Parser for extracting medical entities from prescription text."""
    
    # Common dosage patterns
    DOSAGE_PATTERNS = [
        r'(\d+)\s*mg',
        r'(\d+)\s*ml',
        r'(\d+)\s*mcg',
        r'(\d+)\s*g',
    ]
    
    # Frequency patterns
    FREQUENCY_MAP = {
        'OD': 'Once daily',
        'BD': 'Twice daily',
        'TDS': 'Three times daily',
        'QID': 'Four times daily',
        'SOS': 'As needed',
        'STAT': 'Immediately',
        'PRN': 'When necessary'
    }
    
    def parse_prescription(self, raw_text: str) -> Dict[str, Any]:
        """
        Parse prescription text and extract structured medical data.
        
        Args:
            raw_text: Raw OCR extracted text
            
        Returns:
            Dictionary with parsed medical entities
        """
        try:
            medicines = self._extract_medicines(raw_text)
            patient_info = self._extract_patient_info(raw_text)
            doctor_info = self._extract_doctor_info(raw_text)
            
            parsed_data = {
                'medicines': medicines,
                'patient_info': patient_info,
                'doctor_info': doctor_info,
                'needs_review': self._needs_manual_review(medicines)
            }
            
            logger.info(f"Parsed {len(medicines)} medicines from prescription")
            return parsed_data
            
        except Exception as e:
            logger.error(f"Parsing error: {str(e)}")
            return {
                'medicines': [],
                'patient_info': {},
                'doctor_info': {},
                'needs_review': True,
                'error': str(e)
            }
    
    def _extract_medicines(self, text: str) -> List[Dict[str, Any]]:
        """Extract medicine information from text."""
        medicines = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 5:
                continue
            
            # Look for numbered items or lines with dosage patterns
            if re.match(r'^\d+\.', line) or any(re.search(pattern, line, re.IGNORECASE) for pattern in self.DOSAGE_PATTERNS):
                medicine = self._parse_medicine_line(line)
                if medicine:
                    medicines.append(medicine)
        
        return medicines
    
    def _parse_medicine_line(self, line: str) -> Optional[Dict[str, Any]]:
        """Parse a single medicine line."""
        try:
            # Remove numbering
            line = re.sub(r'^\d+\.\s*', '', line)
            
            # Extract dosage
            dosage = None
            for pattern in self.DOSAGE_PATTERNS:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    dosage = match.group(0)
                    break
            
            # Extract frequency
            frequency = None
            frequency_code = None
            for code, description in self.FREQUENCY_MAP.items():
                if re.search(r'\b' + code + r'\b', line, re.IGNORECASE):
                    frequency = description
                    frequency_code = code
                    break
            
            # Extract duration
            duration = None
            duration_match = re.search(r'x?\s*(\d+)\s*(day|days|week|weeks|month|months)', line, re.IGNORECASE)
            if duration_match:
                duration = duration_match.group(0)
            
            # Extract medicine name (everything before dosage or first special pattern)
            name_parts = re.split(r'\d+\s*mg|\d+\s*ml|OD|BD|TDS|QID|SOS|STAT', line, maxsplit=1)
            medicine_name = name_parts[0].strip() if name_parts else line
            
            # Validate and correct medicine name using database
            if medicine_name:
                validation = medicine_db.validate_medicine_name(medicine_name)
                
                if validation['valid']:
                    corrected_name = validation['corrected_name']
                    medicine_info = validation.get('medicine_info', {})
                    
                    return {
                        'name': corrected_name,
                        'original_name': medicine_name,
                        'dosage': dosage,
                        'frequency': frequency,
                        'frequency_code': frequency_code,
                        'duration': duration,
                        'instructions': line,
                        'validated': True,
                        'confidence': validation['confidence'],
                        'manufacturer': medicine_info.get('manufacturer'),
                        'composition': medicine_info.get('composition')
                    }
                else:
                    # Medicine not found in database, but still return it
                    return {
                        'name': medicine_name,
                        'original_name': medicine_name,
                        'dosage': dosage,
                        'frequency': frequency,
                        'frequency_code': frequency_code,
                        'duration': duration,
                        'instructions': line,
                        'validated': False,
                        'confidence': 'low'
                    }
            
        except Exception as e:
            logger.warning(f"Failed to parse medicine line: {line} - {str(e)}")
        
        return None
    
    def _extract_patient_info(self, text: str) -> Dict[str, Any]:
        """Extract patient information from text."""
        patient_info = {}
        
        # Look for patient name
        name_match = re.search(r'Patient[:\s]+([A-Za-z\s]+)', text, re.IGNORECASE)
        if name_match:
            patient_info['name'] = name_match.group(1).strip()
        
        # Look for age
        age_match = re.search(r'Age[:\s]+(\d+)', text, re.IGNORECASE)
        if age_match:
            patient_info['age'] = int(age_match.group(1))
        
        # Look for date
        date_match = re.search(r'Date[:\s]+(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})', text, re.IGNORECASE)
        if date_match:
            patient_info['date'] = date_match.group(1)
        
        return patient_info
    
    def _extract_doctor_info(self, text: str) -> Dict[str, Any]:
        """Extract doctor information from text."""
        doctor_info = {}
        
        # Look for doctor name
        dr_match = re.search(r'Dr\.?\s+([A-Za-z\s]+)', text, re.IGNORECASE)
        if dr_match:
            doctor_info['name'] = dr_match.group(1).strip()
        
        # Look for signature
        if 'signature' in text.lower():
            doctor_info['signed'] = True
        
        return doctor_info
    
    def _needs_manual_review(self, medicines: List[Dict[str, Any]]) -> bool:
        """Determine if prescription needs manual review."""
        if not medicines:
            return True
        
        # Check if any medicine is missing critical information
        for medicine in medicines:
            if not medicine.get('dosage') or not medicine.get('frequency'):
                return True
        
        return False


# Singleton instance
medical_parser = MedicalParser()
