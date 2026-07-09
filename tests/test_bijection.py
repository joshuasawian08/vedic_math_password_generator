from vedic.urdhva import urdhva_model

def test_odd_multiplier_bijection():
    """
    Proves exhaustively that every possible odd multiplier in an 8-bit space 
    creates a perfect 1-to-1 mapping (bijection), preserving all 256 unique values.
    """
    # Iterate through all possible odd multipliers from 1 to 255
    for multiplier in range(1, 256, 2):
        outputs = set()
        
        # Test against every possible 8-bit input value
        for x in range(256):
            # Apply the Urdhva mixing step and truncate to 8 bits
            result = urdhva_model(x, multiplier, bits=8) & 0xFF
            outputs.add(result)
            
        # If it is a perfect bijection, all 256 inputs must produce 256 unique outputs
        assert len(outputs) == 256, f"Bijection failed for odd multiplier: {multiplier}"

def test_even_multiplier_collapse():
    """
    Proves that even multipliers are a critical failure mode that silently 
    collapses the output range and destroys entropy.
    """
    # Iterate through all possible even multipliers from 0 to 254
    for multiplier in range(0, 256, 2):
        outputs = set()
        
        for x in range(256):
            result = urdhva_model(x, multiplier, bits=8) & 0xFF
            outputs.add(result)
            
        # Even multipliers should ALWAYS result in fewer than 256 unique outputs
        # (Specifically, 128 or fewer, depending on how many times M is divisible by 2)
        assert len(outputs) < 256, f"Even multiplier {multiplier} surprisingly preserved bijection."

if __name__ == "__main__":
    test_odd_multiplier_bijection()
    test_even_multiplier_collapse()
    
    print("Bijection requirement exhaustively verified. All tests passed.")