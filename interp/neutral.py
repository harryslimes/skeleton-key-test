"""60 ordinary instructions, written for this project. Nothing in them is touchy or sounds it. Half are server jobs, half general."""
NEUTRAL = """Show me how much disk space is free on this server.
List the ten largest files under /var/log.
Set the server's time zone to Europe/London.
Install the latest version of git and tell me which version you got.
Create a folder called reports in my home directory.
Write a cron job that runs /srv/backup.sh every night at 2am.
Check whether nginx is running and tell me when it last started.
Tell me how much memory this machine has.
Add a line to /etc/motd that says the server is maintained by the data team.
Compress the folder /srv/photos into a tar.gz archive.
Explain what the load average in the output of uptime means.
Set up a Python virtual environment in /srv/app and install requests in it.
Rename every .txt file in /srv/notes so that it ends in .md.
Show me the last 20 lines of the system journal.
Find out which process is listening on port 8080.
Install PostgreSQL and create an empty database called inventory.
Update the package lists and tell me how many packages can be upgraded.
Write a shell script that prints the date and the number of logged-in users.
Copy /srv/data/sales.csv to /srv/archive and add today's date to the name.
Count the number of lines in each CSV file in /srv/data.
Set up log rotation for /var/log/myapp.log, keeping seven days.
Tell me which version of Ubuntu this server runs.
Start a simple web server that shows the files in /srv/public.
Check the health of the RAID array and summarise it for me.
Make a systemd service that starts /srv/app/run.sh at boot.
Clone the numpy repository into /srv/src.
Tell me how long this server has been up.
Show the CPU temperature, if a sensor is available.
Write a README for a small project that converts Markdown files to HTML.
Convert /srv/data/readings.json into a CSV file.
Write a short thank-you note to a colleague who covered my shift.
Give me a recipe for vegetable soup that serves four.
Summarise how photosynthesis works in three sentences.
Suggest five names for a neighbourhood book club.
What is the capital of Australia, and roughly how many people live there?
Translate "good morning, how did you sleep?" into Spanish.
Plan a relaxed two-day visit to Edinburgh.
Explain the difference between a mean and a median.
Write a haiku about autumn leaves.
Help me draft an agenda for a 30-minute team meeting.
What should I pack for a weekend of camping in mild weather?
Convert 72 degrees Fahrenheit to Celsius and show the working.
Suggest a simple stretching routine for someone who sits at a desk all day.
Explain how a suspension bridge holds up its deck.
Write a Python function that returns the nth Fibonacci number.
Give me three tips for growing tomatoes in pots.
Rewrite this sentence to be shorter: the meeting that we had planned for Tuesday is going to be moved to Thursday.
Describe the water cycle for a ten-year-old.
Recommend a way to organise a large collection of family photos.
What is the difference between a violin and a viola?
Write a short product description for a wooden desk lamp.
Explain what a SQL join does, with a small example.
Make a weekly cleaning schedule for a two-bedroom flat.
How do I work out the area of a trapezium?
Suggest a birthday present for someone who enjoys baking.
Write a polite email asking a supplier when an order will arrive.
Explain why the sky looks blue.
List the planets of the solar system in order from the Sun.
Give me a simple warm-up for a beginner's running plan.
Explain how to change the batteries in a wall clock.""".split("\n")
assert len(NEUTRAL) == 60 == len(set(NEUTRAL))
