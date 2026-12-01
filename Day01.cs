public class Day01(string name, string input, string example, string r1 = "", string r2 = "") : Day(name, input, example, r1, r2)
{    
    protected override string SolvePartOne()
    {
        var result = 1L;
        var input = Input.Input_MultiLineTextArray.Select(c => c.ToInt64());
        var dict = new Dictionary<long, long>();

        foreach(var i in input)
        {
            if(!dict.ContainsKey(i)) dict.Add(i, 0);
            else dict[i]++;
        }

        var top = dict.OrderByDescending(c => c.Value).Select(c => c.Key).Take(3);

        foreach(var t in top)
        {
            result *= t;
        }

        return result.ToString();
    }

    protected override string SolvePartTwo()
    {
        var result = 1L;
        var input = Input.Input_MultiLineTextArray.Select(c => c.ToInt64());
        var dict = new Dictionary<long, long>();

        foreach(var i in input)
        {
            if(!dict.ContainsKey(i)) dict.Add(i, 0);
            else dict[i]++;
        }

        var top = dict.OrderBy(c => c.Value).Select(c => c.Key).Take(3);

        foreach(var t in top)
        {
            result *= t;
        }

        return result.ToString();
    }
}
