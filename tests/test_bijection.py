from vedic.urdhva import urdhva_model

def test_odd_multiplier_bijection():

    for multiplier in range(1, 256, 2):
        outputs = set()

        for x in range(256):
            result = urdhva_model(x, multiplier, bits=8) & 0xFF
            outputs.add(result)

        assert len(outputs) == 256, f"Bijection failed for odd multiplier: {multiplier}"

def test_even_multiplier_collapse():

    for multiplier in range(0, 256, 2):
        outputs = set()
        
        for x in range(256):
            result = urdhva_model(x, multiplier, bits=8) & 0xFF
            outputs.add(result)

        assert len(outputs) < 256, f"Even multiplier {multiplier} surprisingly preserved bijection."

if __name__ == "__main__":
    test_odd_multiplier_bijection()
    test_even_multiplier_collapse()
    
    print("Bijection requirement exhaustively verified. All tests passed.")