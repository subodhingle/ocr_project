"""Medicine database service for Indian medicines."""
import csv
import os
import typing
from difflib import SequenceMatcher
from app.utils.logging import get_logger

logger = get_logger(__name__)


class MedicineDatabase:
    """Service for managing Indian medicine database."""
    
    def __init__(self, csv_path: str = "A_Z_medicines_dataset_of_India.csv"):
        self.csv_path = csv_path
        self.medicines: typing.List[typing.Dict] = []
        self.medicine_names: typing.List[str] = []
        self.load_database()
    
    def load_database(self):
        """Load medicines from CSV file."""
        if not os.path.exists(self.csv_path):
            logger.warning(f"Medicine database not found: {self.csv_path}")
            return
        
        try:
            with open(self.csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.medicines.append(row)
                    self.medicine_names.append(row['name'].lower())
            
            logger.info(f"Loaded {len(self.medicines)} medicines from database")
        except Exception as e:
            logger.error(f"Error loading medicine database: {str(e)}")
    
    def find_medicine(self, query: str, threshold: float = 0.6) -> typing.Optional[typing.Dict]:
        """
        Find medicine by name using fuzzy matching.
        
        Args:
            query: Medicine name to search for
            threshold: Minimum similarity score (0-1)
            
        Returns:
            Medicine dictionary if found, None otherwise
        """
        if not self.medicines:
            return None
        
        query_lower = query.lower().strip()
        best_match = None
        best_score = 0.0
        
        for i, med_name in enumerate(self.medicine_names):
            # Calculate similarity
            score = SequenceMatcher(None, query_lower, med_name).ratio()
            
            # Also check if query is contained in medicine name
            if query_lower in med_name:
                score = max(score, 0.8)
            
            if score > best_score and score >= threshold:
                best_score = score
                best_match = self.medicines[i]
        
        if best_match:
            logger.info(f"Found medicine match: '{query}' -> '{best_match['name']}' (score: {best_score:.2f})")
        
        return best_match
    
    def get_medicine_info(self, medicine_name: str) -> typing.Dict:
        """
        Get detailed information about a medicine.
        
        Args:
            medicine_name: Name of the medicine
            
        Returns:
            Dictionary with medicine information
        """
        medicine = self.find_medicine(medicine_name)
        
        if medicine:
            return {
                'found': True,
                'name': medicine['name'],
                'manufacturer': medicine['manufacturer_name'],
                'composition': self._get_composition(medicine),
                'type': medicine['type'],
                'pack_size': medicine['pack_size_label'],
                'price': medicine['price(₹)'],
                'is_discontinued': medicine['Is_discontinued'] == 'TRUE'
            }
        else:
            return {
                'found': False,
                'name': medicine_name,
                'message': 'Medicine not found in database'
            }
    
    def _get_composition(self, medicine: typing.Dict) -> str:
        """Extract composition from medicine data."""
        comp1 = medicine.get('short_composition1', '').strip()
        comp2 = medicine.get('short_composition2', '').strip()
        
        if comp1 and comp2:
            return f"{comp1} + {comp2}"
        elif comp1:
            return comp1
        elif comp2:
            return comp2
        else:
            return "N/A"
    
    def validate_medicine_name(self, name: str) -> typing.Dict:
        """
        Validate and correct medicine name.
        
        Args:
            name: Medicine name to validate
            
        Returns:
            Dictionary with validation result and corrected name
        """
        medicine = self.find_medicine(name, threshold=0.7)
        
        if medicine:
            return {
                'valid': True,
                'original_name': name,
                'corrected_name': medicine['name'],
                'confidence': 'high',
                'medicine_info': self.get_medicine_info(name)
            }
        else:
            # Try with lower threshold
            medicine = self.find_medicine(name, threshold=0.5)
            if medicine:
                return {
                    'valid': True,
                    'original_name': name,
                    'corrected_name': medicine['name'],
                    'confidence': 'medium',
                    'medicine_info': self.get_medicine_info(name)
                }
            else:
                return {
                    'valid': False,
                    'original_name': name,
                    'corrected_name': name,
                    'confidence': 'low',
                    'message': 'Medicine not found in database'
                }
    
    def search_medicines(self, query: str, limit: int = 10) -> typing.List[typing.Dict]:
        """
        Search for medicines by name.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching medicines
        """
        if not self.medicines:
            return []
        
        query_lower = query.lower().strip()
        matches = []
        
        for medicine in self.medicines:
            med_name = medicine['name'].lower()
            if query_lower in med_name:
                score = SequenceMatcher(None, query_lower, med_name).ratio()
                matches.append({
                    'medicine': medicine,
                    'score': score
                })
        
        # Sort by score
        matches.sort(key=lambda x: x['score'], reverse=True)
        
        return [m['medicine'] for m in matches[:limit]]


# Singleton instance
medicine_db = MedicineDatabase()
