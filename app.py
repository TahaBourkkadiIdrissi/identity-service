from identity.core.security import create_jwt, decode_jwt

if __name__=='__main__':
    user_data = {
        "sub" : "t.bourakkadiidrissi@esisa.ac.ma",
        "role" : "super admin"
        }
    token = create_jwt(user_data)
    print(decode_jwt(token))