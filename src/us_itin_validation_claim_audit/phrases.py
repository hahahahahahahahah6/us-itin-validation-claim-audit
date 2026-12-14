"""Exact documentation wordings and generic call names."""
ITINVALIDATION = (
    'validate itin', 'validates itin', 'validating itin', 'itin validation',
    'itin validator', 'itin validation check', 'check itin', 'checks itin',
    'checking itin', 'itin check', 'itin checker', 'verify itin',
    'verifies itin', 'verifying itin', 'itin verification', 'itin is valid',
    'itin is invalid', 'valid itin', 'invalid itin', 'itin validity',
    'itin format validation', 'validate itin format', 'is valid itin', 'is itin valid',
    'itin format check', 'check itin format', 'validate itin value', 'itin value validation',
    'validate itin number', 'validates itin number', 'validating itin number', 'itin number validation',
    'itin number validator', 'check itin number', 'itin number check', 'verify itin number',
    'itin number verification', 'valid itin number', 'itin number is valid', 'itin number validity',
    'validate us itin', 'us itin validation', 'check us itin', 'verify us itin',
    'us itin verification', 'validate individual taxpayer identification number', 'individual taxpayer identification number validation', 'check individual taxpayer identification number',
    'verify individual taxpayer identification number', 'individual taxpayer identification number verification',
)
NOITINVALIDATION = (
    'no itin validation', 'does not validate itin', 'no itin validator', 'no itin validation check',
    'does not support itin validation', 'without itin validation', 'itin validation not supported', 'itin validation not available',
    'cannot validate itin', 'cannot check itin', 'does not check itin', 'no itin check',
    'does not verify itin', 'no itin verification', 'itin validation not implemented', 'does not validate itin format',
    'does not check itin format', 'no itin format validation', 'cannot verify itin', 'no itin number validation',
    'does not validate itin number', 'no us itin validation', 'does not validate us itin', 'does not validate itin value',
)
GENERIC_NAMES = (
    'validate_itin', 'validates_itin', 'itin_validation', 'itin_validator',
    'check_itin', 'itin_check', 'itin_checker', 'verify_itin',
    'itin_verification', 'is_valid_itin', 'itin_is_valid', 'itin_validity',
    'validate_itin_format', 'itin_format_validation', 'validate_itin_number', 'itin_number_validation',
    'check_itin_number', 'itin_number_check', 'validate_us_itin', 'check_us_itin',
    'validate_individual_taxpayer_identification_number', 'check_individual_taxpayer_identification_number', 'verify_individual_taxpayer_identification_number', 'is_valid_us_itin',
)
README_PROSE_BAN = ITINVALIDATION + NOITINVALIDATION
