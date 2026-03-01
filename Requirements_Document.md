# Requirements Document

1. The website frontend should be built using Vue, with a requirement for a clean, modern, and beautiful design. Avoid outdated designs (especially AI-like layouts) and ensure personalization.

2. The website backend should be built using Python Flask, without using its built-in user registration/login module. Use the sqlite3 library separately for data management.

3. Users are divided into three categories (super, admin, and user).

4. The class fund supports three types of operations:
   - Collect class fees (supports setting number of people + per capita amount, and supports setting online income portion and offline income portion - these two portions can coexist)
   - Income (supports setting income amount, supports setting online or offline, only one of these can exist)
   - Expenses (including time (accurate to day), payer, content, remarks (optional, can be empty), reimbursement status, payment vouchers (image type, at least 1, no more than 9))

5. Only logged-in users can view all class fund usage records on the public board; all categories of users can view the public board.

6. User registration is not supported on the webpage (only login is available on the webpage); support script-based user import, where the script reads import_users.csv from the directory for batch import registration. The CSV includes three columns: first column is username, second column is initial password, third column is user level. This script import can only register admin and user users. All these users must be forced to change their password after first login, so the user table needs a column to record whether the password has been changed.

7. Support using create_super.py to register super users, with interactive input of username and password.

8. Password storage uses hash with salt encryption.

9. Super users can directly view all user information on the webpage (whether password has been changed, user level) and support visual modification of user levels (using dropdown menus).

10. Admin and super users can submit "class fund reimbursement" forms on the webpage, which must fill in payment time, payer (if empty, defaults to the username corresponding to this operation), content, remarks (optional), and upload payment vouchers.

11. Super users can modify submitted class fund reimbursement forms (can modify all information), can set them to "reimbursed" status (by clicking "set as reimbursed" button, not using dropdown menu); can set them to "reimbursement rejected" status (also through button clicks); both operations can be withdrawn (using corresponding buttons); meaning each application has three states.

12. Super users can create income on the webpage (both types of income are supported) and can modify them at any time.

13. The content displayed on the public board includes all income and expenses with non-rejected reimbursement status; the public board displays thumbnails of all payment vouchers by default, supporting click to enlarge to view the original image.

14. All users can see the class fund status bar, which automatically calculates the current remaining class fund based on income and expenses.

15. Support super users to export income and expense reports on the webpage, supporting self-selected time periods, exported in Excel format.

16. Support batch writing of expense content through scripts, reading the import_payout.csv file from the directory, with the first column being time (yyyy-mm-dd format), second column being payer, third column being content, fourth column being the folder where payment voucher images are located (all images in the folder are original images); all expense items written through scripts are in reimbursed status.