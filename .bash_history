cd drive-backend
cat app.py
clear
nano app.py
cd
cd /var/www/html
sudo nano mfa-setup.html
cd
cd drive-backend
ls
nano app.py
./restart_flask.sh
cd
cd /var/www/html
sudo nano mfa-verify.html
curl -i https://minidriveproject.com/api/health
curl -i https://minidriveproject.com/api/mfa/status
sudo nano mfa-setup.html
sudo nano drive.html
sudo nano login.html
cd
cd drive-backend
nano app.py
./restart_flask.sh
history
cat app.py
clear
cd
cd /var/www/html
ls
cat drive.html
clear
ls
cat home.html
cat login.html
clear
ls
cat mfa-challenge
cat mfa-challenge.html
clear
ls
cat mfa-setup.html
clear
ls
cat mfa-verify.html
clear
ls
cat register.html
cd /var
cd /var/www/html
ls
cat login.html
nano login.html
sudo nano login.html
ls -l
ls
cd drive-backend
nano app.py
cd
ls
cd drive-backend
ls
./restart_flask.sh
cd
ls
cd /var/www/html
sudo nano drive.html
sudo nano mfa-setup.html
sudo nano mfa-verify.html
cd
cd drive-backend
ls
nano app.py
export SENDER_EMAIL=no-reply@minidriveproject.com   # must be SES-verified
export AWS_REGION=us-east-2                          # match your SES/Dynamo/S3 region
# restart your backend service here
aws ses send-email   --region us-east-2   --from no-reply@minidriveproject.com   --destination ToAddresses=you@example.com   --message "Subject={Data=MiniDrive test},Body={Text={Data=If you see this, SES works.}}"
aws ses send-email   --region us-east-2   --from no-reply@minidriveproject.com   --destination ToAddresses=kphan220503@gmail.com   --message "Subject={Data=MiniDrive test},Body={Text={Data=If you see this, SES works.}}"
aws ses send-email   --region us-east-2   --from no-reply@minidriveproject.com   --destination ToAddresses=kphan220503@gmail.com   --message "Subject={Data=MiniDrive test},Body={Text={Data=If you see this, SES works.}}"
historyaws sesv2 send-email   --from-email-address no-reply@minidriveproject.com   --destination ToAddresses=kphan220503@gmail.com   --content '{
  923      "Simple":{
  924        "Subject":{"Data":"MiniDrive SES test"},
  925        "Body":{"Text":{"Data":"Hello from SES! If you see this, sending works."}}
6      }    }'
sudo nano SES-Test
./SES-Test
ls
sudo nano SES-Test
sudo rm SES-Test
sudo nano SES.sh
ls
./SES.sh
chmod -x SES.sh
sudo chmod -x SES.sh
ls
./SES.sh
ls -l
sudo chmod -x SES.sh
ls -l
sudo chmod +x SES.sh
ls -l
./SES.sh
# === set these before starting the Flask app ===
export AWS_REGION="us-east-2"
export FRONT_ORIGIN="https://minidriveproject.com"
export SENDER_EMAIL="no-reply@minidriveproject.com"   # must be SES-verified (domain or address)
# (optional) make them permanent
grep -q SENDER_EMAIL ~/.bashrc || cat >> ~/.bashrc <<'EOF'
export AWS_REGION="us-east-2"
export FRONT_ORIGIN="https://minidriveproject.com"
export SENDER_EMAIL="no-reply@minidriveproject.com"
EOF

{   "Version": "2012-10-17",;   "Statement": [;     {       "Effect": "Allow",;       "Action": ["ses:SendEmail", "ses:SendRawEmail"],;       "Resource": "*";     };   ]; }
# however you restart
pkill -f app.py || true
nohup python3 ~/drive-backend/app.py > ~/drive-backend/flask.log 2>&1 &
tail -n 100 -f ~/drive-backend/flask.log
cd
cd /var/www/html
sudo nano register.html
sudo nano verify.html
sudo nano drive.html
cd
ls
cd drive-backend
./restart_flask.sh
cd
cd /var
cd /www/html
ls
cd
cd /var/www/html
ls
sudo nano login.html
sudo nano drive.html
sudo nano login.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano login.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
sudo nano mfa-verify.html
cd
cd drive-backend
ls
nano app.py
./restart_flask.sh
nano app.py
./restart_flask.sh
cd
cd /var/www/html
sudo nano login.html
sudo nano mfa-verify.html
sudo nano mfa-setup.html
sudo nano drive.html
sudo nano register.html
sudo nano verify.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano verify.html
sudo nano login.html
sudo nano mfa-setup.html
cd
cd drive-backend
ls
./restart_flask.sh
cd
cd /var/www/html
sudo nano login.html
cd /var
cd /var/www/html
ls
sudo touch forgot-password.html
sudo nano forgot-password.html
cat login.html
ls -l
cat forgot-password
cat forgot-password.html
cd /var/www/html
ls
cat forgot-password.html
clear
ls
sudo nano home.html
cd
cd drive-backend
./restart_flask.sh
cd
cd var/www/html
cd /var/www/html
ls
sudo nano index.html
sudo nano register.html
sudo nano index.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
sudo nano index.html
sudo nano register.html
sudo nano login.html
cp login.html login.html
cp login.html copy_login.html
sudo cp login.html copy_login.html
ls
sudo nano login.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano login.html
cd /var/www/html
ls
sudo nano login.html
cd
cd drive-backend
./restart_flask.sh
cd
cd var/www/html
cd /var/www/html
sudo nano login.html
cat login.html
cd
cd drive-backend
ls
cat app.py
d
cd
mkdir html_backup
ls
cd /var/www/html
ls
history
cd login.html html_backup
ls
mv copy_login.html html_backup
sudo mv copy_login.html html_backup
ls
cd
cd html_backup
ls
cd
ls
cd backupfile
ls
cd
cd /var/www/html
ls
history
ls
cd
cd html_backup
ls
cat
cd
ls
cd /var/www/html
ls
cp login.html logincopy
sudo cp login.html logincopy
ls
sudo mv logincopy html_backup
ls
cd
cd html_backup
ls
cd
cd /var/www
ls
cd html
ls
cat html_backup
cd
ls
cd /var/www/html
ls
sudo rm html_backup
ls
cd /var/www
ls
mkdir html_backup
ls
sudo mkdir html_backup
ls
cd html
ls
cp login.html loginbackup
sudo cp login.html loginbackup
ls
sudo mv loginbackup /var/www/html_backup
ls
cd /var/www
ls
cd html_backup
ls
cd /var/www/html
ls
sudo cp index.html indexbackup
ls
sudo mv indexbackup /var/www/html_backup
cd /var/www
ls
cd html_backup
ls
ls -l
cd /var
cd /var/www/html
ls 
ls -lls -l\
sudo nano login.html
ls -l
cat verify.html
cat forgot-password.html
sudo nano reset-password.html
sudo nano forgot-password.html
cat verify.html
ls -l
cat mfa-setup.html
sudo nano forgot-password.html
cd var
vd var/
cd var/
cd /var
cd /var/www/html
ls
cat login.html
sudo nano login.html
cat register.html
cd
ls -l
cat drive-backend
cd drive-backend
ls -l
cat app.py
cd
cd /var
cd /var/www/html
ls -l
cd /var
cd /var/www/html
cat login.html
cd 
ls -l
cd drive-backend
ls -l
cat app.py
ls -l
sudo nano app.py
./restart_flask
./restart_flask.sh
nano app.py
./restart_flask.sh
cat app.py
ls -l
cd drive-backend
nano drive-backend
cd drive-backend
cd
ls -l
cd drive-backend
ls -l
cat app.py
nano backend
ls -l
nano app.py
ls -l
cd drive-backend
ls -l
./restart_flask.sh
cat app.py
ls -l
./restart_flask.sh
nano app.py
./restart_flask.sh
tail -f nohup.out
ls -l
cd drive-backend
ls -l
./restart_flask.sh
ls -l
tail -f flask.log
cd /var
cd /var/www/html
ls -l
cat forgot-password.html
nano forgot-password.html
sudo nano forgot-password.html
ls -l
cd
ls -l
cd drive-backend
ls -l
./restart_flask.sh
cd
cd /var
cd /var/www/html
ls -l
cat forgot-password.html
sudo nano forgot-password.html
sudo touch reset-password.html
sudo nano reset-password.html
./restart_flask.sh
ls -l
cd
ls -l
cd drive-backend
ls -l
./restart_flask.sh
cat app.py
sudo nano app.py
ls -l
./restart_flask.sh
echo $SENDER_EMAIL
cd
cd /var
cd /var/www/html
cat forgot-password.html
cat verify.html
cd /var/www/html
ls
sudo nano forgot-password.html
ls
sudo nano mfa-verify.html
cd
ls
cd drive-backend
ls
sudo cp app.py /var/www/html_backup
cd
cd /var/www/
ls
cd html_backup
ls
nano app.py
cd
ls -l
cd /var
cd /var/www/html
ls -l
cat forgot-password.html
nano forgot-password.html
sudo nano forgot-password.html
sudo nano reset-password.html
cd 
ls -l
cd drive-backend
ls -l
./restart_flask.sh
cd
ls -l
cd /var
cd /var/www/html
ls -l
cat forgot-password.html
sudo nano reset-password.html
cd
cd drive-backend
./restart_flask.sh
cd
ls -l
cd /var/www/html
ls -l
sudo nano reset-password.html
cd
cd drive-backend
./restart_flask.sh
nano app.py
./restart_flask.sh
cd
cd /var/www/html
sudo nano forgot-password.html
sudo nano reset-password.html
cd
cd drive-backend
./restart_flask.sh
nano app.py
./restart_flask.sh
nano app.py
./restart_flask.sh
nano app.py
./restart_flask.sh
cd /var/www/html_backup
ls
cat app.py
cd
cd drive-backend
ls
nano app.py
./restart_flask.sh
cd
cd /var/www/html
sudo nano forgot-password.html
sudo nano reset-password.html
cd
cd drive-backend
./restart_flask.sh
sudo apt update
history
cd
ls
cd drive-backend
ls
./restart_flask.sh
cat SES.sh
clear
cd
cd /var/www/html
ls
sudo nano drive.html
ls
sudo drive.html
sudo nano drive.html
cat drive.html
sudo nano drive.html
ls
sudo nano settings.html
cd
cd drive-backend
ls
./restart_flask.sh
cd
cd drive-backend
ls
cat app.py
clear
ls
nano app.py
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano settings.html
cat settings.html
clear
cd 
cd drive-backend
ls
./restart_flask
./restart_flask.sh
ls
nano app.py
./restart_flask.sh
cd
cd /var/www/html
ls
cat drive.html
cd
cd /var/www/html
ls
sudo nano drive.html
cd
cd drive-backend
ls
./restart_flask.sh
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
ls
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flasks.h
./restart_flasks.sh
./restart_flask.sh
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flask
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flash.sh
./restart_flask.sh
cat app.py
cd 
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
history
clear
ls
cd /var/www/html
ls
sudo nano settings.html
cd
cd drive-backend
nano app.py
cd
cd /var/www/html
ls
sudo nano mfa-setup.html
sudo nano mfa-verify.html
sudo nano mfa-setup.html
sudo nano reset-password.html
sudo nano settings.html
cat settings.html
s
ls
sudo nano settings.html
cd
ls
cd drive-backend
./restart_flask.sh
cat app.py
clear
nano app.py
./restart_flask.sh
nano app.py
./restart_flask.sh
history
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
ls -l
cd drive-backend
ls -l\
ls -l
cd drive-backend
ls -l
cd
cd /var
cd /var/www/html
ls -l
cat reset-password.html
nano forgot-password.html
sudo nano forgot-password.html
la -l
ls -l
cd
ls -l
cd /var/www/html
ls -l
sudo touch forgot-password.html
ls -l
cat forgot-password.html
ls -l
cd
ls -l
cd backupfile
ls -l
cd
sl -l
ls -l
cd /var/www/html
ls -l
sudo cp forgot-password.html /home/ec2-user/backupfile/forgot-password.html.BAK
ls /home/ec2-user/backupfile/
ls -l
cd /var/www/html
ls -l
cat forgot-password.html
nano forgot-password.html
sudo nano forgot-password.html
cd
ls -l
cd drive-backend
ls -l
./restart_flask.sh
ls -l
cat app.py
sudo nano app.py
ls -l
./restart_flask.sh
cd
cd /var/www/html
ls -l
cat register.html
history
cd /var/www/html
ls
sudo nano register.html
cd
cd drive-backend
nano app.py
cd
cd /var/www/html
sudo nano register.html
cd
cd drive-backend
./restart_flask
./restart_flask.sh
cd drive-backend
ls
nano app.py
./restart_flask.sh
nano app.py
./restart_flask.sh
 d
cd
cd /var/www/html
ls
sudo nano register.html
cd
cd /var/www/html
ls
sudo nano forgot-password.html
sdudo nano register.html
sudo nano register.html
sudo nano forgot-password.html
cd
cd drive-backend
ls
./restart_flask.sh
ls -l
cd drive-backend
ls -l
cat app.py
cd drive-backend
ls
nano app.py
cd
cd /var/www/html
ls
sudo nano register.html
sudo nano forgot-password.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano reset-password.html
cd drive-backend
./restart_flask.sh
aws ses get-send-quota
cd
history
clear
ls
cd
cat flask.log
cd /var/www/html
ls
cd drive-backend
ls
cat app.pt
cat app.py
ls
nano app.py
ls
./restart_flask.sh
cd
cd /var/www/html
ls
sudo nano settings.html
cat settings.html
sudo nano settings.html
cd
cd drive-backend
ls
./restart_flask.sh
cd /var/www/html
ls
cat login.html
sudo nano login.html
cd
cd drive-backend
nano app.py
./restart_flask.sh
cd /var/www/html
ls
cat mfa-verify.html
sudo nano mfa-verify.html
cd
cd drive-backend
ls
./restart_flask.sh
history
clear
ls /var/www/html
ls
cd /var/www/html
ls
cat drive.html
clear
cat settings.html
clear
sudo nano login.html
ls
sudo nano mfa-verify.html
cat mfa-verify.html
sudo nano mfa-verify.html
cd
cd drive-backend
nano app.py
./restart_flask.sh
cd /var/www/html
sudo nano login.html
sudo nano mfa-verify.html
cd
cd drive-backend
nano app.py
cd drive-backend
nano app.py
./restart_flask.sh
nano app.py
./restart_flask.sh
cd /var/www/html cat drive.html
cd /var/www/html
cat drive.html
clear
ls
cat settings.html
sudo nano settings.html
cd
cd drive-backend
./restart_flask.sh
cd /var/www/html
ls
cat drive.html
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
sudo nano drive.html
cd
cd drive-backend
ls
./restart_flask.sh
ls
history
ls
cd drive-backend
ls
./SES.sh
cat SES.sh
nano SES.sh
ls -l
sudo nano SES.sh
./SES.sh
sudo nano SES.sh
./SES.sh
ls -l
cd drive-backend
ls -l
cat app.py
cd /var/www/html
ls -l
cat drive.html
ls -l
cd drive-backend
ls -l
sudo nano app.py
history
cd drive-backend
./restart_flask.sh
nano -l app.py
history -10
history
clear
./restart_flask.sh
history
clear
cd /var/www/html
ls
cat -l login.html
sudo nano -l login.html
cd /var/www/html
ls
sudo nano -l login.html
cd
cd drive-backend
ls
nano app.py
ls -l
cd drive-backend
ls -l
sudo nano app.py
cat app.py
sudo nano app.py
ls -l
./restart_flask.sh
sudo nano app.py
./restart_flask.sh
sudo nano app.py
./restart_flask.sh
sudo nano app.py
./restart_flask.sh
sudo nano app.py
cat app.py
nano -l app.py
./restart_flask.sh
cd drive-backend
cat app.py
clear
cd /var/www/html
cat drive.html
ls
cd
cd drive-backend
nano app.py
./restart_flask.sh
cd 
cd /var/www/html
sudo nano drive.html
cat drive.html
sudo nano drive.html
cd
cd drive-backend
./restart_flask.sh
ls -l
cd drive-backend
ls -l
cd
cd /var/www/html
ls -l
cd drive-backend
ls -l
cat app.py
sudo apt update
sudo apt install
clear
cd /var/www/html
ls
cat app.html
cd /var/www/html
ls
cat app.html
ls
sudo rm app.html
ls
sudo rm home.html
ls
cd
cd drive-backend
./restart_flask.sh
cd
cd /var/www/html
ls
sudo rm mfa-challenge.html
