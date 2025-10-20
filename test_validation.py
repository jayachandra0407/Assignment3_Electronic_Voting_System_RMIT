import sys
sys.path.insert(0, '/app/app')

from pydantic import ValidationError

try:
    from routes.admin import EndElectionRequest, DecryptRequest
    print("✅ Successfully imported request models")
    
    print('\nTesting EndElectionRequest validation...')
    try:
        test_data = {'signature_private_key': 'simple_test_key'}
        request = EndElectionRequest(**test_data)
        print('✅ EndElectionRequest validation passed')
        print(f'  Request data: {request.dict()}')
    except ValidationError as e:
        print('❌ EndElectionRequest validation failed:')
        for error in e.errors():
            print(f'  - Field: {error["loc"][0] if error["loc"] else "unknown"}')
            print(f'    Error: {error["msg"]}')
            print(f'    Type: {error["type"]}')

    print('\nTesting DecryptRequest validation...')
    try:
        test_data = {'private_key': 'simple_test_key'}
        request = DecryptRequest(**test_data)
        print('✅ DecryptRequest validation passed')
        print(f'  Request data: {request.dict()}')
    except ValidationError as e:
        print('❌ DecryptRequest validation failed:')
        for error in e.errors():
            print(f'  - Field: {error["loc"][0] if error["loc"] else "unknown"}')
            print(f'    Error: {error["msg"]}')
            print(f'    Type: {error["type"]}')

except ImportError as e:
    print(f'❌ Import error: {e}')
    print('Available modules in routes.admin:')
    try:
        import routes.admin as admin_module
        print([x for x in dir(admin_module) if not x.startswith('_')])
    except:
        print('Cannot inspect admin module')