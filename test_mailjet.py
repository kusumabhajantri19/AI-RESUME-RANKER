from mailjet_rest import Client

api_key = "b2442891bfeb67399603550b7b267850"
api_secret = "df177ab67dab6926ddb5c2012a4a37a6"

mailjet = Client(auth=(api_key, api_secret), version='v3.1')
data = {
  'Messages': [
    {
      "From": {
        "Email": "kusumabhajantri350@gmail.com",
        "Name": "CareerHub AI"
      },
      "To": [
        {
          "Email": "kusumabhajantri350@gmail.com",
          "Name": "Test"
        }
      ],
      "Subject": "Mailjet test from Python",
      "TextPart": "If you got this, Mailjet works!"
    }
  ]
}

result = mailjet.send.create(data=data)
print(result.status_code)
print(result.json())
