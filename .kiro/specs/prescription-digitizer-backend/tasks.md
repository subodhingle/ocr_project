# Implementation Plan: AI-Powered Medical Prescription Digitizer Backend

## Overview

This implementation plan breaks down the FastAPI-based prescription digitizer backend into incremental, testable steps. The system will be built layer by layer, starting with core infrastructure, then adding authentication, prescription processing, offline sync, and finally deployment configuration. Each major component includes property-based tests to validate correctness properties from the design document.

## Tasks

- [x] 1. Set up project structure and core infrastructure
  - Create directory structure: `app/api/`, `app/services/`, `app/models/`, `app/schemas/`, `app/security/`, `app/utils/`, `tests/`
  - Set up `pyproject.toml` with dependencies: FastAPI, SQLAlchemy, Pydantic, python-jose, bcrypt, httpx, hypothesis, pytest
  - Create configuration module using Pydantic Settings for environment variables
  - Set up structured logging with appropriate log levels
  - Create database connection module with SQLAlchemy engine and session management
  - _Requirements: 8.1, 8.2, 9.5_

- [ ] 2. Implement database models and migrations
  - [ ] 2.1 Create SQLAlchemy base and enum types
    - Define UserRole enum (ASHA_WORKER, SUPERVISOR, ADMIN)
    - Define Gender enum (MALE, FEMALE, OTHER)
    - Define SyncStatus enum (PENDING, SYNCED, FAILED)
    - Set up declarative base for models
    - _Requirements: 4.1, 4.2_
  
  - [ ] 2.2 Implement User model
    - Create User model with fields: id, username, email, hashed_password, role, region, is_active, timestamps
    - Add unique constraints and indexes on username and email
    - Define relationship to prescriptions
    - _Requirements: 4.2, 6.2_
  
  - [ ] 2.3 Implement Patient model
    - Create Patient model with fields: id, patient_id, name, age, gender, phone, address, created_by, timestamps
    - Add unique constraint and index on patient_id
    - Define relationships to prescriptions and creator user
    - _Requirements: 4.2_
  
  - [ ] 2.4 Implement Prescription model
    - Create Prescription model with fields: id, client_uuid, patient_id, asha_worker_id, image_path, raw_ocr_text, parsed_data (JSONB), sync_status, needs_review, location coordinates, timestamps
    - Add unique constraint and index on client_uuid
    - Define relationships to patient, asha_worker, and medicines
    - _Requirements: 4.2, 4.4, 5.3_
  
  - [ ] 2.5 Implement Medicine and SyncLog models
    - Create Medicine model with fields: id, prescription_id, name, dosage, frequency, duration, instructions, created_at
    - Create SyncLog model with fields: id, batch_id, user_id, counts, status, error_details (JSONB), timestamps
    - Define foreign key relationships
    - _Requirements: 4.2, 5.2_
  
  - [ ]* 2.6 Write property test for foreign key constraint enforcement
    - **Property 13: Foreign key constraint enforcement**
    - **Validates: Requirements 4.3**
  
  - [ ]* 2.7 Write property test for prescription data persistence
    - **Property 14: Prescription data persistence round-trip**
    - **Validates: Requirements 4.4**
  
  - [ ] 2.8 Set up Alembic for database migrations
    - Initialize Alembic configuration
    - Create initial migration with all models
    - Add migration auto-run on container startup
    - _Requirements: 4.5, 10.5_

- [ ] 3. Implement Pydantic schemas for validation
  - [ ] 3.1 Create request schemas
    - UserRegister, UserLogin schemas with validation rules
    - PrescriptionUpload schema with file validation
    - OfflinePrescription schema for sync
    - SyncBatchRequest schema
    - PatientCreate and PatientUpdate schemas
    - _Requirements: 7.1, 7.2_
  
  - [ ] 3.2 Create response schemas
    - Token schema with access_token, token_type, expires_in
    - UserResponse, PatientResponse schemas
    - MedicineResponse schema with all required fields
    - PrescriptionResponse schema with nested medicines
    - SyncItemResult and SyncBatchResponse schemas
    - _Requirements: 3.2, 3.4, 12.6_
  
  - [ ]* 3.3 Write property test for input validation
    - **Property 25: Input validation rejects constraint violations**
    - **Validates: Requirements 7.2**
  
  - [ ]* 3.4 Write property test for medicine JSON fields
    - **Property 12: Medicine JSON contains required fields**
    - **Validates: Requirements 3.4**
  
  - [ ]* 3.5 Write property test for prescription JSON metadata
    - **Property 11: Prescription JSON contains required metadata**
    - **Validates: Requirements 3.2, 3.3**

- [ ] 4. Implement authentication and security
  - [ ] 4.1 Create password hashing utilities
    - Implement hash_password using bcrypt with cost factor 12
    - Implement verify_password for authentication
    - _Requirements: 6.2_
  
  - [ ] 4.2 Create JWT token handling
    - Implement create_access_token with configurable expiration
    - Implement verify_token and decode_token
    - Define token payload structure with sub, username, role, exp
    - _Requirements: 6.1, 6.3_
  
  - [ ] 4.3 Create RBAC authorization utilities
    - Implement check_permission function for role-based access
    - Define permission matrix for ASHA_WORKER, SUPERVISOR, ADMIN roles
    - Create dependency for extracting current user from JWT
    - _Requirements: 6.4, 6.5, 6.6, 6.7_
  
  - [ ]* 4.4 Write property test for password hashing
    - **Property 21: Password hashing prevents plaintext storage**
    - **Validates: Requirements 6.2**
  
  - [ ]* 4.5 Write property test for JWT validation
    - **Property 22: JWT validation rejects invalid tokens**
    - **Validates: Requirements 6.3, 6.8**
  
  - [ ]* 4.6 Write property test for valid login JWT claims
    - **Property 20: Valid login produces JWT with required claims**
    - **Validates: Requirements 6.1**
  
  - [ ]* 4.7 Write property test for RBAC enforcement
    - **Property 23: Role-based access control enforcement**
    - **Validates: Requirements 6.5, 6.6, 6.7**
  
  - [ ]* 4.8 Write property test for authorization failures
    - **Property 24: Authorization failures return 403**
    - **Validates: Requirements 6.9**

- [ ] 5. Checkpoint - Ensure core infrastructure tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Implement OCR service integration
  - [ ] 6.1 Create OCR client service
    - Implement async httpx client for Sarvome API
    - Add bearer token authentication to requests
    - Implement 30-second timeout configuration
    - Parse OCR API response to extract raw text
    - _Requirements: 1.2, 1.5_
  
  - [ ] 6.2 Implement image validation
    - Validate image format (JPG, PNG, PDF only)
    - Validate image size (max 10MB)
    - Validate image content (basic file header check)
    - _Requirements: 1.1, 7.3_
  
  - [ ] 6.3 Add error handling for OCR failures
    - Handle timeout errors with descriptive messages
    - Handle HTTP errors (4xx, 5xx) from OCR service
    - Log all OCR failures with context
    - _Requirements: 1.4, 9.2_
  
  - [ ]* 6.4 Write property test for image validation
    - **Property 1: Image validation rejects invalid inputs**
    - **Validates: Requirements 1.1**
  
  - [ ]* 6.5 Write property test for OCR authentication
    - **Property 2: OCR requests include authentication**
    - **Validates: Requirements 1.2**
  
  - [ ]* 6.6 Write property test for OCR text storage
    - **Property 3: OCR text storage round-trip**
    - **Validates: Requirements 1.3**
  
  - [ ]* 6.7 Write property test for OCR error handling
    - **Property 4: OCR service failures produce descriptive errors**
    - **Validates: Requirements 1.4**
  
  - [ ]* 6.8 Write property test for file upload validation
    - **Property 26: File upload validation**
    - **Validates: Requirements 7.3**

- [ ] 7. Implement medical entity parser
  - [ ] 7.1 Create regex-based entity extraction
    - Implement extract_dosages with pattern: `(\d+(?:\.\d+)?)\s*(mg|ml|g|mcg|tablets?|caps?|drops?)`
    - Implement extract_frequencies with pattern: `\b(OD|BD|TDS|QID|PRN|SOS|QD|BID|TID)\b`
    - Implement extract_durations with pattern: `(\d+)\s*(days?|weeks?|months?|hrs?|hours?)`
    - Implement extract_medicines using common Indian medicine names database
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  
  - [ ] 7.2 Implement prescription text parser
    - Create parse_prescription_text that orchestrates all extraction methods
    - Implement validation to check for required entities
    - Set needs_review flag when required entities are missing
    - Return structured ParsedEntities object
    - _Requirements: 2.5_
  
  - [ ]* 7.3 Write property test for medicine extraction
    - **Property 5: Medicine name extraction**
    - **Validates: Requirements 2.1**
  
  - [ ]* 7.4 Write property test for dosage extraction
    - **Property 6: Dosage pattern extraction**
    - **Validates: Requirements 2.2**
  
  - [ ]* 7.5 Write property test for frequency extraction
    - **Property 7: Frequency pattern extraction**
    - **Validates: Requirements 2.3**
  
  - [ ]* 7.6 Write property test for duration extraction
    - **Property 8: Duration pattern extraction**
    - **Validates: Requirements 2.4**
  
  - [ ]* 7.7 Write property test for incomplete prescription flagging
    - **Property 9: Incomplete prescriptions flagged for review**
    - **Validates: Requirements 2.5**

- [ ] 8. Implement prescription service
  - [ ] 8.1 Create prescription creation workflow
    - Implement create_prescription service method
    - Validate user permissions before processing
    - Call OCR service to extract text from image
    - Parse OCR text using medical entity parser
    - Structure data as JSON matching the standardized format
    - Store prescription with transaction (prescription + medicines)
    - Return prescription with server-assigned ID
    - _Requirements: 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 3.1, 4.4_
  
  - [ ] 8.2 Implement prescription CRUD operations
    - Implement get_prescription with RBAC checks
    - Implement list_prescriptions with filtering and pagination
    - Implement update_prescription with RBAC checks
    - Implement delete_prescription with RBAC checks
    - _Requirements: 6.5, 6.6, 6.7_
  
  - [ ]* 8.3 Write property test for prescription JSON serialization
    - **Property 10: Prescription JSON serialization round-trip**
    - **Validates: Requirements 3.1, 3.5**
  
  - [ ]* 8.4 Write unit tests for prescription CRUD operations
    - Test get_prescription with different roles
    - Test list_prescriptions with filters
    - Test update and delete with authorization
    - _Requirements: 6.5, 6.6, 6.7_

- [ ] 9. Implement offline sync service
  - [ ] 9.1 Create sync batch processing
    - Implement sync_batch service method
    - Process prescriptions in batch with individual error handling
    - Track sync status for each prescription
    - Generate batch_id for tracking
    - Create SyncLog entry for the batch
    - _Requirements: 5.1, 5.2_
  
  - [ ] 9.2 Implement duplicate detection
    - Check for existing prescriptions by client_uuid
    - Return DUPLICATE status for existing prescriptions
    - Skip processing for duplicates
    - _Requirements: 5.3_
  
  - [ ] 9.3 Implement conflict resolution
    - Compare timestamps for conflicting prescriptions
    - Apply last-write-wins strategy
    - Update existing prescription with newer data
    - _Requirements: 5.6_
  
  - [ ] 9.4 Implement sync status tracking
    - Create get_sync_status method to query SyncLog
    - Return detailed results for each prescription in batch
    - Include server-assigned IDs for successful syncs
    - _Requirements: 5.4, 5.5_
  
  - [ ]* 9.5 Write property test for batch processing
    - **Property 15: Batch processing preserves all items**
    - **Validates: Requirements 5.1, 5.4**
  
  - [ ]* 9.6 Write property test for sync status tracking
    - **Property 16: Sync status tracking completeness**
    - **Validates: Requirements 5.2**
  
  - [ ]* 9.7 Write property test for duplicate detection
    - **Property 17: Duplicate detection by UUID**
    - **Validates: Requirements 5.3**
  
  - [ ]* 9.8 Write property test for server ID return
    - **Property 18: Successful sync returns server IDs**
    - **Validates: Requirements 5.5**
  
  - [ ]* 9.9 Write property test for conflict resolution
    - **Property 19: Conflict resolution preserves latest data**
    - **Validates: Requirements 5.6**

- [ ] 10. Checkpoint - Ensure business logic tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 11. Implement API endpoints
  - [ ] 11.1 Create authentication endpoints
    - POST /api/v1/auth/register - user registration with password hashing
    - POST /api/v1/auth/login - authentication with JWT generation
    - POST /api/v1/auth/refresh - token refresh
    - POST /api/v1/auth/logout - token invalidation
    - _Requirements: 6.1, 6.2, 12.1_
  
  - [ ] 11.2 Create prescription endpoints
    - POST /api/v1/prescriptions/upload - upload and process prescription image
    - GET /api/v1/prescriptions/{prescription_id} - retrieve single prescription
    - GET /api/v1/prescriptions/ - list prescriptions with filters
    - PUT /api/v1/prescriptions/{prescription_id} - update prescription
    - DELETE /api/v1/prescriptions/{prescription_id} - delete prescription
    - Add JWT authentication dependency to all endpoints
    - Add RBAC checks to all endpoints
    - _Requirements: 6.3, 6.4, 12.1_
  
  - [ ] 11.3 Create sync endpoints
    - POST /api/v1/sync/prescriptions - batch sync offline prescriptions
    - GET /api/v1/sync/status/{batch_id} - get sync batch status
    - Add JWT authentication and RBAC checks
    - _Requirements: 5.1, 5.4, 12.1_
  
  - [ ] 11.4 Create patient endpoints
    - POST /api/v1/patients/ - create new patient
    - GET /api/v1/patients/{patient_id} - retrieve patient
    - GET /api/v1/patients/ - list patients
    - PUT /api/v1/patients/{patient_id} - update patient
    - Add JWT authentication and RBAC checks
    - _Requirements: 12.1_
  
  - [ ] 11.5 Create health and monitoring endpoints
    - GET /health - health check endpoint
    - GET /metrics - metrics endpoint (if monitoring configured)
    - _Requirements: 9.7, 10.6_
  
  - [ ]* 11.6 Write property test for HTTP status codes
    - **Property 39: HTTP status code correctness**
    - **Validates: Requirements 12.3**
  
  - [ ]* 11.7 Write property test for error response format
    - **Property 40: Error response format consistency**
    - **Validates: Requirements 12.4**
  
  - [ ]* 11.8 Write unit tests for API endpoints
    - Test authentication flow
    - Test prescription upload flow
    - Test sync flow
    - Test error responses
    - _Requirements: 12.1, 12.3, 12.4_

- [ ] 12. Implement logging and monitoring
  - [ ] 12.1 Create logging middleware
    - Log all API requests with timestamp, user_id, method, endpoint, status
    - Log request duration
    - Use structured logging format (JSON)
    - _Requirements: 9.1_
  
  - [ ] 12.2 Add authentication logging
    - Log all login attempts with username and outcome
    - Log token refresh attempts
    - Log logout events
    - _Requirements: 9.3_
  
  - [ ] 12.3 Add prescription operation logging
    - Log OCR requests with prescription_id
    - Log entity extraction results
    - Log database writes
    - Log sync operations
    - _Requirements: 9.4_
  
  - [ ] 12.4 Implement sensitive data filtering
    - Create log filter to redact passwords, tokens, API keys
    - Redact patient medical details from logs
    - Ensure only masked data appears in logs
    - _Requirements: 8.5, 9.6_
  
  - [ ]* 12.5 Write property test for API request logging
    - **Property 30: API request logging completeness**
    - **Validates: Requirements 9.1**
  
  - [ ]* 12.6 Write property test for error logging
    - **Property 31: Error logging completeness**
    - **Validates: Requirements 9.2**
  
  - [ ]* 12.7 Write property test for authentication logging
    - **Property 32: Authentication attempt logging**
    - **Validates: Requirements 9.3**
  
  - [ ]* 12.8 Write property test for prescription operation logging
    - **Property 33: Prescription operation logging**
    - **Validates: Requirements 9.4**
  
  - [ ]* 12.9 Write property test for log level appropriateness
    - **Property 34: Log level appropriateness**
    - **Validates: Requirements 9.5**
  
  - [ ]* 12.10 Write property test for sensitive data exclusion
    - **Property 29: Sensitive data exclusion from logs**
    - **Validates: Requirements 8.5, 9.6**

- [ ] 13. Implement error handling and resilience
  - [ ] 13.1 Add retry logic for external services
    - Implement exponential backoff for OCR service (1s, 2s, 4s)
    - Implement retry for database connections
    - Add circuit breaker for OCR service
    - _Requirements: 11.1, 11.5_
  
  - [ ] 13.2 Implement request queuing for OCR unavailability
    - Create queue for deferred OCR processing
    - Return deferred status to client
    - Process queue when service becomes available
    - _Requirements: 11.2_
  
  - [ ] 13.3 Add global exception handler
    - Catch all unhandled exceptions
    - Log error with full context and stack trace
    - Return generic 500 error to client
    - Ensure server continues serving requests
    - _Requirements: 11.4_
  
  - [ ]* 13.4 Write property test for retry with exponential backoff
    - **Property 35: External service retry with exponential backoff**
    - **Validates: Requirements 11.1**
  
  - [ ]* 13.5 Write property test for OCR queuing
    - **Property 36: OCR unavailability queuing**
    - **Validates: Requirements 11.2**
  
  - [ ]* 13.6 Write property test for unhandled exception resilience
    - **Property 37: Unhandled exception resilience**
    - **Validates: Requirements 11.4**
  
  - [ ]* 13.7 Write property test for batch partial failure
    - **Property 38: Batch operation partial failure handling**
    - **Validates: Requirements 11.6**

- [ ] 14. Implement security hardening
  - [ ] 14.1 Add input sanitization
    - Sanitize all string inputs to prevent SQL injection
    - Sanitize inputs to prevent XSS attacks
    - Validate and sanitize file uploads
    - _Requirements: 7.4_
  
  - [ ] 14.2 Configure CORS and HTTPS
    - Set up CORS middleware with allowed origins from config
    - Enforce HTTPS in production (redirect HTTP to HTTPS)
    - Add security headers (HSTS, X-Content-Type-Options, etc.)
    - _Requirements: 7.5_
  
  - [ ] 14.3 Add rate limiting (optional enhancement)
    - Implement rate limiting per user/IP
    - Configure limits for different endpoint types
    - Return 429 Too Many Requests when exceeded
    - _Requirements: Future enhancement_
  
  - [ ]* 14.4 Write property test for input sanitization
    - **Property 27: Input sanitization prevents injection**
    - **Validates: Requirements 7.4**
  
  - [ ]* 14.5 Write property test for validation error messages
    - **Property 28: Validation errors are descriptive but safe**
    - **Validates: Requirements 7.6**

- [ ] 15. Checkpoint - Ensure all application tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 16. Create deployment configuration
  - [ ] 16.1 Create Dockerfile
    - Use multi-stage build (builder + runtime)
    - Install Python dependencies
    - Copy application code
    - Set up non-root user for security
    - Expose configurable port
    - Set entrypoint to run migrations then start server
    - _Requirements: 10.1, 10.3, 10.5_
  
  - [ ] 16.2 Create Docker Compose configuration
    - Define app service with environment variables
    - Define PostgreSQL service with persistent volume
    - Set up network between services
    - Configure health checks
    - _Requirements: 10.2_
  
  - [ ] 16.3 Create environment configuration files
    - Create .env.example with all required variables
    - Document each configuration variable
    - Create separate configs for dev, staging, prod
    - _Requirements: 8.1, 8.2, 8.4_
  
  - [ ] 16.4 Create deployment documentation
    - Document Docker deployment steps
    - Document cloud deployment (AWS/Azure/DigitalOcean)
    - Document environment variable configuration
    - Document database migration process
    - _Requirements: 10.4_

- [ ] 17. Create API documentation
  - [ ] 17.1 Configure OpenAPI/Swagger
    - Enable FastAPI automatic OpenAPI generation
    - Add endpoint descriptions and examples
    - Document all request/response schemas
    - Add authentication documentation
    - _Requirements: 12.1, 12.6_
  
  - [ ] 17.2 Add API versioning
    - Implement v1 API prefix
    - Document versioning strategy
    - _Requirements: 12.5_
  
  - [ ] 17.3 Create README and developer documentation
    - Document project setup
    - Document API usage examples
    - Document testing procedures
    - Document deployment procedures
    - _Requirements: 12.6_

- [ ] 18. Final integration and testing
  - [ ]* 18.1 Run all property tests
    - Execute all 40 property tests with 100+ iterations each
    - Verify all properties pass
    - _Requirements: All testable requirements_
  
  - [ ]* 18.2 Run all unit tests
    - Execute all unit tests
    - Verify code coverage meets 80% threshold
    - _Requirements: All requirements_
  
  - [ ]* 18.3 Run integration tests
    - Test end-to-end prescription upload flow
    - Test offline sync flow
    - Test authentication and authorization flows
    - _Requirements: All requirements_
  
  - [ ] 18.4 Perform manual testing
    - Test with real prescription images
    - Test offline sync with mobile app simulation
    - Test error scenarios
    - Verify logging and monitoring
    - _Requirements: All requirements_

- [x] 19. Final checkpoint - Production readiness
  - Ensure all tests pass, ask the user if questions arise.
  - Verify deployment configuration is complete
  - Verify documentation is complete
  - System is ready for deployment

## Notes

- Tasks marked with `*` are optional property-based and unit tests that can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at major milestones
- Property tests validate universal correctness properties (40 properties total)
- Unit tests validate specific examples and edge cases
- The implementation follows a bottom-up approach: infrastructure → security → business logic → API → deployment
- All sensitive data (passwords, tokens, patient data) must be handled securely throughout implementation
- The system is designed for production deployment with proper error handling, logging, and monitoring
