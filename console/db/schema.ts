import {sqliteTable,text,integer,primaryKey} from 'drizzle-orm/sqlite-core'
export const events=sqliteTable("events",{
 owner:text("owner").notNull(),task:text("task").notNull(),seq:integer("seq").notNull(),
 project:text("project").notNull(),expert:text("expert").notNull(),title:text("title").notNull(),
 state:text("state").notNull(),note:text("note").notNull(),stamp:integer("stamp").notNull()
},t=>[primaryKey({columns:[t.owner,t.task,t.seq]})])
