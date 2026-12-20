CREATE TABLE `events` (
	`owner` text NOT NULL,
	`task` text NOT NULL,
	`seq` integer NOT NULL,
	`project` text NOT NULL,
	`expert` text NOT NULL,
	`title` text NOT NULL,
	`state` text NOT NULL,
	`note` text NOT NULL,
	`stamp` integer NOT NULL,
	PRIMARY KEY(`owner`, `task`, `seq`)
);
