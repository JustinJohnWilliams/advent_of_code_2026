public class Day02(string name, string input, string example, string r1 = "", string r2 = "") : Day(name, input, example, r1, r2)
{
    protected override string SolvePartOne()
    {
        var result = 0;
        var input = Input.Input_SingleLineText.Trim();

        result += input.TravelDistance();

        return result.ToString();
    }

    protected override string SolvePartTwo()
    {
        var result = 0;
        var input = Input.Input_SingleLineText.Trim();

        // Greedy af r(6) v(5) b(4) g(3) y(2) o(1)
        var rearranged = string.Concat(input.OrderByDescending(c => 'r'.DistanceTo(c)));

        result += rearranged.TravelDistance();

        return result.ToString();
    }
}

public static class Day02Extensions
{
    private const string Waypoints = "roygbv";


    // from: r
    // to:   b
    // ((((4 - 0 = 4) + 5) = 9 % 6 = 3) + 1) = 4

    public static int DistanceTo(this char from, char to) =>
        (Waypoints.IndexOf(to) - Waypoints.IndexOf(from) + 5) % 6 + 1;

    public static int TravelDistance(this string program) =>
        program.Prepend('r').Zip(program, (from, to) => from.DistanceTo(to)).Sum();
}
