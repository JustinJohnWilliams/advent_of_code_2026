var days = new IDay[]
{
    new Day01("Day 01: Dusty Shed",             "01.txt", "01.txt",     "239018234",    "136246968"),
    new Day02("Day 02: Fulminating Farmland",   "02.txt", "02.txt",     "3315",         "5407"),
    new Day03("Day 03: Foggy Forest",      "03.txt", "03.txt",     "", ""),
    new Day04("Day 04: Perilous Pier",     "04.txt", "04.txt",     "", ""),
    new Day05("Day 05: Rhythmic Factory",  "05.txt", "05.txt",     "", ""),
    new Day06("Day 06: Obscured Airfield", "06.txt", "06.txt",     "", ""),
    new Day07("Day 07: Lava Flows",        "07.txt", "07.txt",     "", ""),
    new Day08("Day 08: Word Pass",         "08.txt", "08.txt",     "", ""),
    new Day09("Day 09: Peaceful Parlor",   "09.txt", "09.txt",     "", ""),
    new Day10("Day 10: Icy Expanse",       "10.txt", "10.txt",     "", ""),
    new Day11("Day 11: Sprawling Warehouse", "11.txt", "11.txt",     "", ""),
    new Day12("Day 12: Unfathomable Workshop", "12.txt", "12.txt",     "", ""),
};

var sb = new StringBuilder();
var starCount = 0;
var table = new ConsoleTable("Day", "Result", "Time (ms)", "");
var sw = Stopwatch.StartNew();

foreach (var day in days)
{
    var p1 = day.PartOne();
    var p2 = day.PartTwo();

    if (day.Expected1.IsStringNotNullOrEmpty())
    {
        if (p1.result != day.Expected1) table.AddRow($"---ERROR---", $"{p1.result} != {day.Expected1}", "", "");
        else table.AddRow($"{day.Name}", p1.result, p1.ms, day.SilverStar() ? "✩" : day.GoldStar() ? "★" : "");
    }
    if (day.Expected2.IsStringNotNullOrEmpty())
    {
        if (p2.result != day.Expected2) table.AddRow($"⤷ ---ERROR---", $"{p2.result} != {day.Expected2}", "", "");
        else table.AddRow($"⤷ Part 2", p2.result, p2.ms, day.GoldStar() ? "★" : "");
    }

    if(day.SilverStar())
    {
        sb.Append('✩');
        starCount++;
    }

    if(day.GoldStar())
    {
        sb.Append('★');
        starCount+=2;
    }
}

sw.Stop();
var ms = sw.Elapsed.TotalMilliseconds;

table.AddRow("", "", "", "-");
table.AddRow("TOTAL", sb.ToString(), ms, $"{starCount}");

table.Write(Format.MarkDown);
