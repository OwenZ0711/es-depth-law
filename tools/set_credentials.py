"""Store your course kdb+ login in the system keyring, in the layout the class notebooks use.

Run once per machine:   python tools/set_credentials.py
Nothing is written to the repository and nothing is printed back.
"""
import getpass
import keyring

SERVICE = 'tpr-mscf-kx.tepper.cmu.edu'

def main():
    user = input('Andrew ID: ').strip()
    password = getpass.getpass('Course kdb+ password (input hidden): ')
    if not user or not password:
        raise SystemExit('Nothing stored: both fields are required.')
    keyring.set_password(SERVICE, '__andrewid__', user)
    keyring.set_password(SERVICE, user, password)
    print('Stored. Check the setup with:  python tools/check_env.py')

if __name__ == '__main__':
    main()
