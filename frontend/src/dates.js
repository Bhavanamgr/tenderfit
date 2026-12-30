// Today's date in India as YYYY-MM-DD, the format date inputs use.
export function todayInIndia() {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(new Date());
}
