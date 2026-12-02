using System.Text;

public class Day02(string name, string input, string example, string r1 = "", string r2 = "") : Day(name, input, example, r1, r2)
{
    protected override string SolvePartOne()
    {
        var result = 0;
        var input = Input.Input_SingleLineText.ToCharArray();
        var curr = 'r';

        foreach(var i in input)
        {
            int weight = (curr, i) switch
            {
                ('r', 'o') => 1,
                ('r', 'y') => 2, 
                ('r', 'g') => 3, 
                ('r', 'b') => 4, 
                ('r', 'v') => 5, 
                ('r', 'r') => 6, 
                ('o', 'y') => 1, 
                ('o', 'g') => 2, 
                ('o', 'b') => 3, 
                ('o', 'v') => 4, 
                ('o', 'r') => 5, 
                ('o', 'o') => 6, 
                ('y', 'g') => 1, 
                ('y', 'b') => 2, 
                ('y', 'v') => 3, 
                ('y', 'r') => 4, 
                ('y', 'o') => 5, 
                ('y', 'y') => 6, 
                ('g', 'b') => 1, 
                ('g', 'v') => 2, 
                ('g', 'r') => 3, 
                ('g', 'o') => 4, 
                ('g', 'y') => 5, 
                ('g', 'g') => 6, 
                ('b', 'v') => 1, 
                ('b', 'r') => 2, 
                ('b', 'o') => 3, 
                ('b', 'y') => 4, 
                ('b', 'g') => 5, 
                ('b', 'b') => 6, 
                ('v', 'r') => 1, 
                ('v', 'o') => 2, 
                ('v', 'y') => 3, 
                ('v', 'g') => 4, 
                ('v', 'b') => 5, 
                ('v', 'v') => 6, 
                _ => 0
            };

            result += weight;
            curr = i;
        }
        

        return result.ToString();
    }

    protected override string SolvePartTwo()
    {
        var result = 0;
        var input = Input.Input_SingleLineText.ToCharArray();

        var sb = new StringBuilder();

        // rvbgyo

        var rs = input.Count(c => c == 'r');
        var os = input.Count(c => c == 'o');
        var ys = input.Count(c => c == 'y');
        var gs = input.Count(c => c == 'g');
        var bs = input.Count(c => c == 'b');
        var vs = input.Count(c => c == 'v');

        for(int i = 0; i < rs; i++) sb.Append('r');
        for(int i = 0; i < vs; i++) sb.Append('v');
        for(int i = 0; i < bs; i++) sb.Append('b');
        for(int i = 0; i < gs; i++) sb.Append('g');
        for(int i = 0; i < ys; i++) sb.Append('y');
        for(int i = 0; i < os; i++) sb.Append('o');

        // Console.WriteLine(sb.ToString());
        var curr = 'r';

        foreach(var i in sb.ToString())
        {
            int weight = (curr, i) switch
            {
                ('r', 'o') => 1,
                ('r', 'y') => 2, 
                ('r', 'g') => 3, 
                ('r', 'b') => 4, 
                ('r', 'v') => 5, 
                ('r', 'r') => 6, 
                ('o', 'y') => 1, 
                ('o', 'g') => 2, 
                ('o', 'b') => 3, 
                ('o', 'v') => 4, 
                ('o', 'r') => 5, 
                ('o', 'o') => 6, 
                ('y', 'g') => 1, 
                ('y', 'b') => 2, 
                ('y', 'v') => 3, 
                ('y', 'r') => 4, 
                ('y', 'o') => 5, 
                ('y', 'y') => 6, 
                ('g', 'b') => 1, 
                ('g', 'v') => 2, 
                ('g', 'r') => 3, 
                ('g', 'o') => 4, 
                ('g', 'y') => 5, 
                ('g', 'g') => 6, 
                ('b', 'v') => 1, 
                ('b', 'r') => 2, 
                ('b', 'o') => 3, 
                ('b', 'y') => 4, 
                ('b', 'g') => 5, 
                ('b', 'b') => 6, 
                ('v', 'r') => 1, 
                ('v', 'o') => 2, 
                ('v', 'y') => 3, 
                ('v', 'g') => 4, 
                ('v', 'b') => 5, 
                ('v', 'v') => 6, 
                _ => 0
            };

            // Console.WriteLine($"{curr} => {i} == {weight}");

            result += weight;
            curr = i;
        }

        return result.ToString();
    }
}
